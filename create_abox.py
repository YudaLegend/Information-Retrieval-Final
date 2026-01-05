import pandas as pd
from rdflib import Graph, Literal, Namespace, URIRef
from rdflib.namespace import RDF, RDFS, XSD
import ast
import re

# Define the namespace (should be consistent with TBOX)
EX = Namespace("http://sdmproject2.org/")

def sanitize_for_uri(text):
    """Sanitizes a string to be used as part of a URI."""
    if not isinstance(text, str):
        text = str(text)
    text = re.sub(r'[^\w\s-]', '', text).strip() # Keep alphanumeric, spaces, hyphens
    text = re.sub(r'[-\s]+', '_', text) # Replace spaces and hyphens with underscore
    return text

def generate_abox(df, output_path="abox_generated_cleaned.ttl"):
    """
    Generates an ABOX in Turtle format from the provided DataFrame,
    aligned with the provided TBOX.
    """
    graph = Graph()

    # Bind prefixes for readability (optional, but good practice)
    graph.bind("ex", EX)
    graph.bind("rdf", RDF)
    graph.bind("rdfs", RDFS)
    graph.bind("xsd", XSD)

    # Sets to keep track of defined entities to avoid duplicate definitions
    defined_entities = {
        "authors": set(),      # Stores author URIs
        "affiliations": set(),
        "topics": set(),
        "publications": set(), # Stores conference/journal URIs (generic publication venues)
        "assigners": set(),    # Stores assigner URIs (who are also authors)
        "editions": set(),
        "volumes": set(),
        "proceedings": set(),  # Stores proceedings URIs (specific type of publication)
        "papers": set(),       # Stores paper URIs
        "reviewers": set()     # Stores reviewer URIs (who are also authors)
    }

    for index, row in df.iterrows():
        # --- Paper ---
        paper_id = str(row['id'])
        paper_uri = EX[f"paper_{paper_id}"]
        if paper_uri not in defined_entities["papers"]:
            graph.add((paper_uri, RDF.type, EX.Paper))
            graph.add((paper_uri, EX.hasTitle, Literal(row['title'], datatype=XSD.string)))
            if pd.notna(row['abstract']):
                graph.add((paper_uri, EX.hasAbstract, Literal(row['abstract'], datatype=XSD.string)))
            if pd.notna(row['year']):
                graph.add((paper_uri, EX.hasYear, Literal(str(row['year']), datatype=XSD.gYear)))
            defined_entities["papers"].add(paper_uri)

        # --- Authors and Affiliations ---
        authors_list = ast.literal_eval(row['authors']) if pd.notna(row['authors']) else []
        affiliations_list = ast.literal_eval(row['affiliation']) if pd.notna(row['affiliation']) else []

        corresponding_author_name = str(row['author']) if pd.notna(row['author']) else None

        for i, author_name_str in enumerate(authors_list):
            author_name = str(author_name_str)
            author_uri = EX[f"author_{sanitize_for_uri(author_name)}"]

            if author_uri not in defined_entities["authors"]:
                graph.add((author_uri, RDF.type, EX.Author))
                graph.add((author_uri, EX.hasName, Literal(author_name, datatype=XSD.string)))
                defined_entities["authors"].add(author_uri)

            if i < len(affiliations_list):
                affiliation_name = str(affiliations_list[i])
                if pd.notna(affiliation_name) and affiliation_name.lower() != 'nan': # Ensure affiliation is valid
                    affiliation_uri = EX[f"affiliation_{sanitize_for_uri(affiliation_name)}"]
                    if affiliation_uri not in defined_entities["affiliations"]:
                        #graph.add((affiliation_uri, RDF.type, EX.Affiliation))
                        graph.add((affiliation_uri, EX.hasAffiliationName, Literal(affiliation_name, datatype=XSD.string)))
                        defined_entities["affiliations"].add(affiliation_uri)
                    graph.add((author_uri, EX.affiliatesIn, affiliation_uri))
            
            if corresponding_author_name and author_name == corresponding_author_name:
                graph.add((paper_uri, EX.actsAsCorrespondingAuthor, author_uri))
            else:
                graph.add((paper_uri, EX.hasAuthor, author_uri))

        # --- References (Citations) ---
        references_list = ast.literal_eval(row['references']) if pd.notna(row['references']) else []
        for ref_id_str in references_list:
            ref_id = str(ref_id_str)
            # Ensure the referenced paper exists or will be created
            # For simplicity, we assume cited papers are also in the dataset or will be defined.
            # If not, they would be dangling URIs, which is acceptable in RDF.
            cited_paper_uri = EX[f"paper_{ref_id}"] 
            graph.add((paper_uri, EX.cites, cited_paper_uri))

        # --- Topics ---
        topics_list = ast.literal_eval(row['topic']) if pd.notna(row['topic']) else []

        for topic_name_str in topics_list:
            topic_name = str(topic_name_str)
            topic_uri = EX[f"topic_{sanitize_for_uri(topic_name)}"]
            if topic_uri not in defined_entities["topics"]:
                graph.add((topic_uri, RDF.type, EX.Topic))
                graph.add((topic_uri, EX.hasKeywordValue, Literal(topic_name, datatype=XSD.string)))
                defined_entities["topics"].add(topic_uri)
            graph.add((paper_uri, EX.hasTopic, topic_uri))

        # --- Publication Venue, Edition/Volume, Proceedings, Assigner ---
        publication_name = str(row['publication'])
        publication_type = str(row['publication_type']).lower()
        assigner_name = str(row['assigner'])
        
        assigner_uri = None # Initialize assigner_uri
        if pd.notna(assigner_name):
            assigner_uri = EX[f"author_{sanitize_for_uri(assigner_name)}"] # Assigner is an Author
            if assigner_uri not in defined_entities["authors"]: # 
                #graph.add((assigner_uri, RDF.type, EX.Author))
                graph.add((assigner_uri, EX.hasName, Literal(assigner_name, datatype=XSD.string)))
                defined_entities["authors"].add(assigner_uri)
        
        if publication_type == 'proceedings':
            conf_year_int = int(row['conference_year'])
            conf_city = str(row['conference_city'])

            conf_uri = EX[f"conference_{sanitize_for_uri(publication_name)}"]
            edition_uri = EX[f"edition_{sanitize_for_uri(publication_name)}_{conf_city}_{conf_year_int}"]
            
            if conf_uri not in defined_entities["publications"]: # Using "publications" for general venues
                graph.add((conf_uri, RDF.type, EX.Conference)) 
                graph.add((conf_uri, EX.hasPublicationName, Literal(publication_name, datatype=XSD.string)))
                defined_entities["publications"].add(conf_uri)
            
            if edition_uri not in defined_entities["editions"]:
                #graph.add((edition_uri, RDF.type, EX.Edition))
                graph.add((edition_uri, EX.heldInYear, Literal(str(conf_year_int), datatype=XSD.gYear)))
                if pd.notna(row['conference_city']):
                    graph.add((edition_uri, EX.heldInCity, Literal(str(row['conference_city']), datatype=XSD.string)))
                graph.add((edition_uri, EX.inConference, conf_uri))
                defined_entities["editions"].add(edition_uri)

            graph.add((paper_uri, EX.submittedTo, conf_uri))
            if row['published_paper'] == True:
                graph.add((paper_uri, EX.publishedInEdition, edition_uri))
            
            if assigner_uri and assigner_uri not in defined_entities["assigners"]:
                #graph.add((assigner_uri, RDF.type, EX.ConferenceChair)) # Assigner is ConferenceChair
                graph.add((assigner_uri, EX.isChairOf, conf_uri))
                defined_entities["assigners"].add(assigner_uri) # Track specific role assignment

        elif publication_type == 'journal' and pd.notna(row['journal_year']) and pd.notna(row['journal_volume']):
            journal_year_int = int(row['journal_year'])
            # Keep original journal_volume for literal, sanitize for URI part
            journal_volume_literal = str(row['journal_volume'])
            journal_volume_uri_part = sanitize_for_uri(journal_volume_literal)

            journal_uri = EX[f"journal_{sanitize_for_uri(publication_name)}"]
            volume_uri = EX[f"volume_{sanitize_for_uri(publication_name)}_vol{journal_volume_uri_part}_{journal_year_int}"]

            if journal_uri not in defined_entities["publications"]: # Using "publications" for general venues
                graph.add((journal_uri, RDF.type, EX.Journal)) 
                graph.add((journal_uri, EX.hasPublicationName, Literal(publication_name, datatype=XSD.string)))
                defined_entities["publications"].add(journal_uri)

            if volume_uri not in defined_entities["volumes"]:
                #graph.add((volume_uri, RDF.type, EX.Volume))
                graph.add((volume_uri, EX.hasNameVolume, Literal(journal_volume_literal, datatype=XSD.string)))
                graph.add((volume_uri, EX.hasJournalYear, Literal(str(journal_year_int), datatype=XSD.string)))
                graph.add((volume_uri, EX.inJournal, journal_uri))
                defined_entities["volumes"].add(volume_uri)
            
            graph.add((paper_uri, EX.submittedTo, journal_uri))
            if row['published_paper'] == True:
                graph.add((paper_uri, EX.publishedInJournalVolume, volume_uri))
            
            if assigner_uri and assigner_uri not in defined_entities["assigners"]: 
                #graph.add((assigner_uri, RDF.type, EX.JournalEditor)) # Assigner is JournalEditor
                graph.add((assigner_uri, EX.isEditorOf, journal_uri))
                defined_entities["assigners"].add(assigner_uri) # Track specific role assignment

        # --- Reviews and Reviewers ---
        reviews_data = row['reviews']
        if pd.notna(reviews_data):
            if isinstance(reviews_data, str):
                decisions_list_eval = ast.literal_eval(reviews_data)
            else: # handles cases where it might already be a list (e.g. if CSV was processed differently)
                decisions_list_eval = reviews_data 
        else:
            decisions_list_eval = []

        for idx, decision_val in enumerate(decisions_list_eval):
            decision_str = str(decision_val).lower() 

            review_uri = EX[f"review_{paper_id}_{idx}"]
            # Reviewer URI: anonymous instance for each review.
            reviewer_instance_uri = EX[f"reviewer_{paper_id}_{idx}"]

            if reviewer_instance_uri not in defined_entities["reviewers"]:
                #graph.add((reviewer_instance_uri, RDF.type, EX.Reviewer))
                defined_entities["reviewers"].add(reviewer_instance_uri)
            
            #graph.add((review_uri, RDF.type, EX.Review))
            graph.add((review_uri, EX.reviewContext, Literal(decision_str, datatype=XSD.string))) 
            
            graph.add((review_uri, EX.hasReviewer, reviewer_instance_uri))
            graph.add((paper_uri, EX.hasReview, review_uri))
            graph.add((paper_uri, EX.isReviewedBy, reviewer_instance_uri)) 
            
            if assigner_uri: 
                graph.add((reviewer_instance_uri, EX.reviewerAssignedBy, assigner_uri)) 
                graph.add((review_uri, EX.assignedBy, assigner_uri))

    # Serialize the graph to Turtle
    ttl_data = graph.serialize(format="turtle")
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(ttl_data)
    print(f"ABOX generated and saved to {output_path}")
    return ttl_data

if __name__ == '__main__':
    # Load your dataset
    # Ensure the CSV file path is correct
    data = pd.read_csv('./datasetB.csv') 
    df = pd.DataFrame(data)

    print("Processing DataFrame to generate ABOX...")
    generated_ttl = generate_abox(df, output_path="research_publication_abox.ttl")
    # print("\n--- Generated TTL (first 1000 chars) ---")
    # print(generated_ttl[:1000])
