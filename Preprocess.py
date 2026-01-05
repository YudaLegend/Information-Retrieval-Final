import pandas as pd
import numpy as np
import random
import ast
import nltk
from nltk.tokenize import word_tokenize
from nltk import pos_tag
from datetime import datetime
import json
from neo4j import GraphDatabase
from generateReviews import generate_review_bank2, generate_review_bank3

# --- Data Preprocessing ---
print("Starting script: Preprocesssing data.")

# Set seed for reproducibility
np.random.seed(42)
random.seed(42)
random_np = np.random.RandomState(42)
random_py = random.Random(42)

# Define paths
# Note: This script assumes 'data.csv' exists in the same directory.
neo4j_path_A3 = './datasetB.csv'

# Download necessary NLTK packages
# nltk.download('averaged_perceptron_tagger')
# nltk.download('punkt')

# Read initial data
# Create a dummy dataframe if 'data.csv' is not present to allow script execution

df = pd.read_csv('data.csv')


# Replace all nan values with empty strings
df.replace(np.nan, '', inplace=True)

# Fix variable types
df.n_citation = df.n_citation.astype(int)
df.year = df.year.astype(int)
df.title = df.title.astype(str)
df.venue = df.venue.astype(str)
df.abstract = df.abstract.astype(str)
df.id = df.id.astype(str)

# Select 5 journals and conferences
journals = []
conferences = []

unique_venues = set(df.venue)
for i in unique_venues:
    if 'journal' in i.lower() and len(journals) < 5:
        journals.append(i)
    if 'conference' in i.lower() and len(conferences) < 5:
        conferences.append(i)

# Ensure we have at least one of each for the random assignment to work
if not journals: journals.append('default journal')
if not conferences: conferences.append('default conference')

def randomAssignVenue():
    venue_type = random_py.choices(population=['journal', 'conference'], weights=[0.35, 0.65])[0]
    if venue_type == 'journal':
        publication = random_np.choice(journals)
    else:
        publication = random_np.choice(conferences)
    return publication

df['publication'] = [randomAssignVenue() for _ in range(len(df))]
df.drop(columns=['venue'], inplace=True)

# Process authors and references from string lists to lists
df['authors'] = df.authors.apply(lambda x: ast.literal_eval(x) if x != '' else [])
df['author'] = df.authors.apply(lambda x: x[0] if x else 'Unknown')
df['references'] = df.references.apply(lambda x: ast.literal_eval(x) if x != '' else [])

# Add 5 selected authors to every paper
all_authors = set()
df['authors'].apply(all_authors.update)
if len(all_authors) >= 5:
    selected_authors = random_np.choice(list(all_authors), 5, replace=False)
    df['authors'] = df['authors'].apply(lambda x: x + list(selected_authors))

# Randomly assign paper year in a specific range
current_year = datetime.now().year
df['year'] = random_np.randint(current_year - 10, current_year - 6, size=len(df))

# Extract topics from the publication venue
def extract_relevant_words(text):
    text = text.lower()
    tokenized_words = word_tokenize(text)
    tagged_words = pos_tag(tokenized_words)
    nouns = [tagged_word[0].lower() for tagged_word in tagged_words if tagged_word[1] in ['NN', 'NNS', 'JJ']]
    result = [word for word in nouns if word not in ['symposium', 'conference', 'international', 'journal']]
    return [text] if not result else result

def format_topic(text):
    if len(text) < 2:
        return ', '.join(text)
    else:
        last_word = text[-1]
        other_words = text[:-1]
        return ', '.join(other_words) + ' and ' + last_word

df['topic'] = df.publication.apply(extract_relevant_words)
df['topic'] = df.topic.apply(format_topic)

# Create journal and conference columns
df['journal'] = df.publication.apply(lambda x: x if 'journal' in x.lower() else '')
df['conference'] = df['publication'].apply(lambda x: x if 'conference' in x.lower() else '')

# Hand-make citations between papers in the dataset
paper_ids = set(df.id)
list_references = []
for index, paper in df.iterrows():
    paper_id = paper['id']
    cited_papers = set(paper['references'])
    cited_papers.add(paper_id)
    available_papers = list(paper_ids - cited_papers)
    if len(available_papers) > 50:
        random_papers = random_np.choice(available_papers, size=50, replace=False)
        update_cited_papers = paper['references'] + list(random_papers)
        list_references.append(json.dumps(update_cited_papers))
    else:
        list_references.append(json.dumps(paper['references']))

df['references'] = list_references

# Generate random reviews
def generate_reviewers_A2():
    author_list = list(all_authors)
    reviewers_list = []
    for authors in df.authors:
        reviewers = []
        authors_set = set(authors)
        while len(reviewers) < 3:
            author = random_np.choice(author_list)
            if author not in authors_set and author not in reviewers:
                reviewers.append(author)
        reviewers_list.append(reviewers)
    return reviewers_list

def generate_random_reviews_A2(reviewers, reviews):
    return [random_np.choice(reviews) for _ in reviewers]

reviews_bank = generate_review_bank2()
df['reviewers'] = generate_reviewers_A2()
df['reviews'] = df['reviewers'].apply(lambda x: generate_random_reviews_A2(x, reviews_bank))
df['reviewers'] = df['reviewers'].apply(json.dumps)
df['reviews'] = df['reviews'].apply(json.dumps)
df['authors'] = df['authors'].apply(json.dumps)

# Create conference editions and journal volumes
cities = ['City_A', 'City_B', 'City_C', 'City_D']
years = [current_year - 5 + i for i in range(5)]
editions = [(random_py.choice(cities), random_py.choice(years)) for _ in range(4)]
journal_year = []
conference_year = []
conference_city = []

for index, row in df.iterrows():
    if row['conference'] != '':
        edition = random_py.choice(editions)
        conference_year.append(edition[1])
        conference_city.append(edition[0])
    else:
        conference_year.append('')
        conference_city.append('')
    if row['journal'] != '':
        journal_year.append(random_np.randint(row['year'] + 1, row['year'] + 5))
    else:
        journal_year.append('')

df['conference_year'] = conference_year
df['conference_city'] = conference_city
df['journal_year'] = journal_year
df['journal_volume'] = [random_np.randint(1, 123) for _ in range(len(df))]

# Save the intermediate dataset (optional, but was in the original notebook)
# df.to_csv(neo4j_path_A2, index=False)
# print(f"Data from A.2 processing saved to {neo4j_path_A2}")

# --- Evolving the graph ---

# Fix variable types again for the evolving part
df.authors = df.authors.apply(lambda x: ast.literal_eval(x) if isinstance(x, str) else [])
df.journal_year = pd.to_numeric(df.journal_year, errors='coerce').astype('Int64')
df.conference_year = pd.to_numeric(df.conference_year, errors='coerce').astype('Int64')
df.journal.replace('', np.nan, inplace=True)
df.conference.replace('', np.nan, inplace=True)


# Functions for creating author organizations
def list_authors():
    author_list = []
    for authors in df.authors:
        for author in authors:
            if author not in author_list:
                author_list.append(author)
    return author_list

organizations = ['Organization_A', 'Organization_B', 'Organization_C', 'Organization_D', 'Organization_E',
                 'University_A', 'University_B', 'University_C', 'University_D', 'University_E']

def generate_authors_organizations():
    authors_org = {}
    author_list = list_authors()
    for author in author_list:
        authors_org[author] = random_np.choice(organizations)
    return authors_org

def create_organizations_column(authors, authors_org):
    return [authors_org.get(author, 'Unknown_Org') for author in authors]

# Functions for assigning max_reviews for each publication
def conference_journals_reviews():
    conference_journals = {}
    max_number_of_reviews = 7
    for _, row in df.iterrows():
        if pd.notna(row['conference']):
            if row['conference'] not in conference_journals:
                conference_journals[row['conference']] = random_np.randint(4, max_number_of_reviews)
        elif pd.notna(row['journal']):
            if row['journal'] not in conference_journals:
                 conference_journals[row['journal']] = random_np.randint(4, max_number_of_reviews)
    return conference_journals

# Create maxreview and affiliation columns
conference_journals_max_reviews = conference_journals_reviews()
df['maxreview'] = df.apply(
    lambda row: conference_journals_max_reviews.get(row['conference'] if pd.notna(row['conference']) else row['journal']),
    axis=1
)
authors_org = generate_authors_organizations()
df['affiliation'] = df['authors'].apply(lambda x: create_organizations_column(x, authors_org))

# Generate new reviews, decisions, and reviewers
def generate_reviewers_A3():
    author_list = list_authors()
    reviewers_list = []
    for _, row in df.iterrows():
        reviewers = []
        num_reviewers = 3
        count = 0
        authors_set = set(row.authors)
        while count < num_reviewers:
            author = random_np.choice(author_list)
            if author not in authors_set and author not in reviewers:
                reviewers.append(author)
            count += 1
        reviewers_list.append(reviewers)
    return reviewers_list

def generate_random_reviews_decisions(reviews_bank):
    all_reviews, all_decisions = [], []
    for _, row in df.iterrows():
        reviewer_reviews, suggested_decision = [], []
        for _ in range(len(row.reviewers)):
            review, is_positive = random_py.choice(reviews_bank)
            reviewer_reviews.append(review)
            suggested_decision.append(is_positive)
        all_reviews.append(reviewer_reviews)
        all_decisions.append(suggested_decision)
    return all_reviews, all_decisions

reviews_bank_3 = generate_review_bank3()
df['reviewers'] = generate_reviewers_A3()
df['reviews'], df['reviewers_suggested_decision'] = generate_random_reviews_decisions(reviews_bank_3)

# Determine if a paper is published
df['published_paper'] = df['reviewers_suggested_decision'].apply(lambda x: x.count('true') / len(x) >= 0.5)

# Regenerate topics from a predefined list
topics_list = ['data management', 'indexing', 'data modeling', 'big data', 'data processing', 'data storage', 'data querying',
               'neural networks', 'supervised learning', 'classification', 'regression', 'deep learning', 'image recognition',
               'object detection', 'image segmentation', 'visual tracking', 'convolutional networks', 'text mining', 'sentiment analysis',
               'language modeling', 'machine translation', 'information extraction', 'process automation', 'intelligent control systems',
               'smart sensors', 'IoT in automation']

df['topic'] = [list(np.random.choice(topics_list, size=5)) for _ in range(len(df))]

# Regenerate references based on topic similarity
def regenerate_references(df):
    new_references = []
    for idx, row in df.iterrows():
        paper_id = row['id']
        paper_topics = set(row['topic'])
        # Find candidate papers: not self, at least one topic in common
        candidates = df[df['id'] != paper_id].copy()
        candidates['topic_set'] = candidates['topic'].apply(set)
        candidates = candidates[candidates['topic_set'].apply(lambda t: len(paper_topics & t) > 0)]
        if not candidates.empty:
            num_refs = min(len(candidates), np.random.randint(1, 4))
            refs = candidates['id'].sample(n=num_refs, random_state=np.random.randint(0, 10000)).tolist()
            new_references.append(refs)
        else:
            new_references.append([])
    df['references'] = new_references
    return df

df = regenerate_references(df)

# Assign editors/chairs
df['publication_type'] = df.apply(lambda row: 'journal' if pd.notna(row.get('journal')) else 'proceedings', axis=1)

# Get all authors for each conference/journal to select chairs/editors from
conference_chairs, journal_editors = {}, {}
for conf in df['conference'].dropna().unique():
    all_authors = {author for authors_list in df[df['conference'] == conf]['authors'] for author in authors_list}
    conference_chairs[conf] = list(all_authors)

for journ in df['journal'].dropna().unique():
    all_authors = {author for authors_list in df[df['journal'] == journ]['authors'] for author in authors_list}
    journal_editors[journ] = list(all_authors)

def assigner_for_row(row):
    candidates = []
    if row['publication_type'] == 'journal' and row['journal'] in journal_editors:
        candidates = [a for a in journal_editors[row['journal']] if a not in row['authors'] and a != row['author']]
    elif row['publication_type'] == 'proceedings' and row['conference'] in conference_chairs:
        candidates = [a for a in conference_chairs[row['conference']] if a not in row['authors'] and a != row['author']]
    
    return random.choice(candidates) if candidates else None

df['assigner'] = df.apply(assigner_for_row, axis=1)

# Final JSON formatting for CSV storage
for col in ['authors', 'references', 'reviewers', 'reviews', 'reviewers_suggested_decision', 'affiliation', 'topic', 'published_paper']:
     if col in df.columns:
        df[col] = df[col].apply(json.dumps)

# Save the final evolved dataset
df.to_csv(neo4j_path_A3, index=False)
print(f"Final data saved to {neo4j_path_A3}")
print("Script finished successfully.")