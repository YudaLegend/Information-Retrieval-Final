from rdflib import Graph, Namespace, URIRef, Literal
from rdflib.namespace import RDF, RDFS, XSD

# Define a namespace for our ontology
EX = Namespace("http://sdmproject2.org/")

# Create a new graph
g = Graph()

# Bind the namespace to a prefix for more readable output
g.bind("ex", EX)
g.bind("rdfs", RDFS)
g.bind("rdf", RDF)
g.bind("xsd", XSD)

# --- Define Classes ---
print("--- Defining Classes ---")

# Core Concepts
paper = EX.Paper
author = EX.Author
publication = EX.Publication # Superclass for Proceedings and Journal
review = EX.Review
topic = EX.Topic # For keywords
affiliation = EX.Affiliation # For author affiliation (e.g., university, company)

# Publication Venues
conference = EX.Conference
journal = EX.Journal
proceedings = EX.Proceedings # Publication record for Conference/Workshop
edition = EX.Edition # For Conference/Workshop editions
volume = EX.Volume

# Roles
reviewer = EX.Reviewer # A reviewer is an Author
assigner = EX.Assigner # A person who assigns a review
conference_chair = EX.ConferenceChair # A conference chair is an Author
journal_editor = EX.JournalEditor # A journal editor is an Author

# Add classes to the graph

g.add((paper, RDF.type, RDFS.Class))
g.add((paper, RDFS.label, Literal("Paper")))

g.add((author, RDF.type, RDFS.Class))
g.add((author, RDFS.label, Literal("Author")))

g.add((publication, RDF.type, RDFS.Class))
g.add((publication, RDFS.label, Literal("Publication")))

g.add((review, RDF.type, RDFS.Class))
g.add((review, RDFS.label, Literal("Review")))

g.add((topic, RDF.type, RDFS.Class))
g.add((topic, RDFS.label, Literal("Topic")))

g.add((affiliation, RDF.type, RDFS.Class))
g.add((affiliation, RDFS.label, Literal("Affiliation")))

g.add((conference, RDF.type, RDFS.Class))
g.add((conference, RDFS.subClassOf, publication)) 
g.add((conference, RDFS.label, Literal("Conference")))

g.add((journal, RDF.type, RDFS.Class))
g.add((journal, RDFS.subClassOf, publication))
g.add((journal, RDFS.label, Literal("Journal")))

g.add((proceedings, RDF.type, RDFS.Class))
g.add((proceedings, RDFS.subClassOf, publication))
g.add((proceedings, RDFS.label, Literal("Proceedings")))

g.add((edition, RDF.type, RDFS.Class))
g.add((edition, RDFS.label, Literal("Edition")))

g.add((volume, RDF.type, RDFS.Class))
g.add((volume, RDFS.label, Literal("Volume")))

g.add((reviewer, RDF.type, RDFS.Class))
g.add((reviewer, RDFS.subClassOf, author)) # Reviewers are scientists and therefore relevant authors
g.add((reviewer, RDFS.label, Literal("Reviewer")))

g.add((assigner, RDF.type, RDFS.Class))
g.add((assigner, RDFS.label, Literal("Assigner")))
g.add((assigner, RDFS.subClassOf, author)) 
g.add((assigner, RDFS.comment, Literal("A person who assigns a review to a paper.")))

g.add((conference_chair, RDF.type, RDFS.Class))
g.add((conference_chair, RDFS.subClassOf, assigner))
g.add((conference_chair, RDFS.label, Literal("Conference Chair")))

g.add((journal_editor, RDF.type, RDFS.Class))
g.add((journal_editor, RDFS.subClassOf, assigner))
g.add((journal_editor, RDFS.label, Literal("Journal Editor")))


# --- Define Properties ---
print("\n--- Defining Properties ---")

# Paper related properties
has_author = EX.hasAuthor # Inverse of writes
has_year = EX.hasYear # Year of publication
acts_as_corresponding_author = EX.actsAsCorrespondingAuthor
cites = EX.cites
has_topic = EX.hasTopic # Connects Paper to Topic (keyword)
has_abstract = EX.hasAbstract
submitted_to = EX.submittedTo 
affiliates_in = EX.affiliatesIn 
has_name = EX.hasName 
has_publication_name = EX.hasPublicationName 
has_affiliation_name = EX.hasAffiliationName 
has_title = EX.hasTitle # Title of the paper

g.add((has_title, RDF.type, RDF.Property))
g.add((has_title, RDFS.label, Literal("has title")))
g.add((has_title, RDFS.domain, paper))
g.add((has_title, RDFS.range, XSD.string)) # Title is a literal string


g.add((has_author, RDF.type, RDF.Property))
g.add((has_author, RDFS.label, Literal("has author")))
g.add((has_author, RDFS.domain, paper))
g.add((has_author, RDFS.range, author))

g.add((has_year, RDF.type, RDF.Property))
g.add((has_year, RDFS.label, Literal("has year")))
g.add((has_year, RDFS.domain, paper))
g.add((has_year, RDFS.range, XSD.gYear)) # Year is a literal


g.add((acts_as_corresponding_author, RDF.type, RDF.Property))
g.add((acts_as_corresponding_author, RDFS.label, Literal("acts as corresponding author")))
g.add((acts_as_corresponding_author, RDFS.subPropertyOf, has_author)) # A corresponding author is an author
g.add((acts_as_corresponding_author, RDFS.domain, paper))
g.add((acts_as_corresponding_author, RDFS.range, author))

g.add((cites, RDF.type, RDF.Property))
g.add((cites, RDFS.label, Literal("cites")))
g.add((cites, RDFS.domain, paper))
g.add((cites, RDFS.range, paper))

g.add((has_topic, RDF.type, RDF.Property))
g.add((has_topic, RDFS.label, Literal("has topic")))
g.add((has_topic, RDFS.domain, paper))
g.add((has_topic, RDFS.range, topic)) # Range is the Topic class

has_keyword_value = EX.hasKeywordValue # Property for the actual keyword string if Topic is an instance

g.add((has_keyword_value, RDF.type, RDF.Property))
g.add((has_keyword_value, RDFS.label, Literal("has keyword value")))
g.add((has_keyword_value, RDFS.domain, topic))
g.add((has_keyword_value, RDFS.range, XSD.string))


g.add((has_abstract, RDF.type, RDF.Property))
g.add((has_abstract, RDFS.label, Literal("has abstract")))
g.add((has_abstract, RDFS.domain, paper))
g.add((has_abstract, RDFS.range, XSD.string)) # Abstract is a literal string

g.add((has_name, RDF.type, RDF.Property))
g.add((has_name, RDFS.label, Literal("has name")))
g.add((has_name, RDFS.domain, author))
g.add((has_name, RDFS.range, XSD.string))

g.add((has_publication_name, RDF.type, RDF.Property))
g.add((has_publication_name, RDFS.label, Literal("has publication name")))
g.add((has_publication_name, RDFS.domain, publication))
g.add((has_publication_name, RDFS.range, XSD.string)) # Publication name is a literal string


g.add((submitted_to, RDF.type, RDF.Property))
g.add((submitted_to, RDFS.label, Literal("submitted to")))
g.add((submitted_to, RDFS.domain, paper))
g.add((submitted_to, RDFS.range, publication)) # Can be Conference, Workshop, or Journal


g.add((affiliates_in, RDF.type, RDF.Property))
g.add((affiliates_in, RDFS.label, Literal("affiliates in")))
g.add((affiliates_in, RDFS.domain, author))
g.add((affiliates_in, RDFS.range, affiliation))

g.add((has_affiliation_name, RDF.type, RDF.Property))
g.add((has_affiliation_name, RDFS.label, Literal("has affiliation name")))
g.add((has_affiliation_name, RDFS.domain, affiliation))
g.add((has_affiliation_name, RDFS.range, XSD.string)) 

# Publication related properties
in_conference = EX.inConference

g.add((in_conference, RDF.type, RDF.Property)) # More specific link from Conf/Workshop to Edition
g.add((in_conference, RDFS.label, Literal("in conference")))
g.add((in_conference, RDFS.domain, edition)) # Domain ex:Conference or ex:Workshop
g.add((in_conference, RDFS.range, conference))

# Edition & Volume related properties
held_in_city = EX.heldInCity # Venue city
held_during_period = EX.heldDuringPeriod
held_in_year = EX.heldInYear

g.add((held_in_city, RDF.type, RDF.Property))
g.add((held_in_city, RDFS.label, Literal("held in city")))
g.add((held_in_city, RDFS.domain, edition))
g.add((held_in_city, RDFS.range, XSD.string)) # Or a more complex Venue class

g.add((held_during_period, RDF.type, RDF.Property))
g.add((held_during_period, RDFS.label, Literal("held during period")))
g.add((held_during_period, RDFS.domain, edition))
g.add((held_during_period, RDFS.range, XSD.string)) # Or xsd:dateRange if available/needed

g.add((held_in_year, RDF.type, RDF.Property))
g.add((held_in_year, RDFS.label, Literal("held in year")))
g.add((held_in_year, RDFS.domain, edition))
g.add((held_in_year, RDFS.range, XSD.gYear))


published_in_editions = EX.publishedInEdition
published_in_journal_volume = EX.publishedInJournalVolume

g.add((published_in_editions, RDF.type, RDF.Property))
g.add((published_in_editions, RDFS.label, Literal("published in proceedings")))
g.add((published_in_editions, RDFS.domain, paper))
g.add((published_in_editions, RDFS.range, edition))

g.add((published_in_journal_volume, RDF.type, RDF.Property)) # This implies the Journal as well
g.add((published_in_journal_volume, RDFS.label, Literal("published in journal volume")))
g.add((published_in_journal_volume, RDFS.domain, paper))
g.add((published_in_journal_volume, RDFS.range, volume)) # The paper is published in a Journal

in_journal = EX.inJournal # For Journal
has_name_volume = EX.hasNameVolume # For Journal volume name
has_journal_year = EX.hasJournalYear # For Journal volume year
#has_journal_name = EX.hasNameJournal # For Journal volume name

# g.add((has_journal_name, RDF.type, RDF.Property))
# g.add((has_journal_name, RDFS.label, Literal("has journal name")))
# g.add((has_journal_name, RDFS.domain, volume)) # Domain ex:Journal
# g.add((has_journal_name, RDFS.range, XSD.string)) # Or a more complex Journal class

g.add((in_journal, RDF.type, RDF.Property))
g.add((in_journal, RDFS.label, Literal("in journal")))
g.add((in_journal, RDFS.domain, volume)) # Domain ex:Journal
g.add((in_journal, RDFS.range, journal)) # Range ex:Volume

g.add((has_name_volume, RDF.type, RDF.Property))
g.add((has_name_volume, RDFS.label, Literal("has name volume")))
g.add((has_name_volume, RDFS.domain, volume)) # Or a specific Publication Event / ArticleInJournal class
g.add((has_name_volume, RDFS.range, XSD.string)) # Or integer

g.add((has_journal_year, RDF.type, RDF.Property))
g.add((has_journal_year, RDFS.label, Literal("has journal year")))
g.add((has_journal_year, RDFS.comment, Literal("The year of a journal volume where a paper is published.")))
g.add((has_journal_year, RDFS.domain, volume)) # Or a specific Publication Event / ArticleInJournal class
g.add((has_journal_year, RDFS.range, XSD.string))

# Review related properties
has_review = EX.hasReview
assigned_by = EX.assignedBy # Chair or Editor assigns review
has_reviewer = EX.hasReviewer # Connects Review to Reviewer
review_context = EX.reviewContext 

g.add((review_context, RDF.type, RDF.Property)) # Connects the Paper (event) to the Review (event)
g.add((review_context, RDFS.label, Literal("review context")))
g.add((review_context, RDFS.domain, review))
g.add((review_context, RDFS.range, XSD.string))

g.add((has_review, RDF.type, RDF.Property))
g.add((has_review, RDFS.label, Literal("has review")))
g.add((has_review, RDFS.domain, paper))
g.add((has_review, RDFS.range, review))

g.add((has_reviewer, RDF.type, RDF.Property)) # Connects the Review (event) to the Reviewer (person)
g.add((has_reviewer, RDFS.label, Literal("has reviewer (for a review object)")))
g.add((has_reviewer, RDFS.domain, review))
g.add((has_reviewer, RDFS.range, reviewer)) # Range is the Reviewer class


g.add((assigned_by, RDF.type, RDF.Property))
g.add((assigned_by, RDFS.label, Literal("assigned by")))
g.add((assigned_by, RDFS.domain, review)) # A review is assigned by someone
g.add((assigned_by, RDFS.range, assigner)) 

is_reviewed_by = EX.isReviewedBy

g.add((is_reviewed_by, RDF.type, RDF.Property))
g.add((is_reviewed_by, RDFS.label, Literal("is reviewed by person")))
g.add((is_reviewed_by, RDFS.domain, paper))
g.add((is_reviewed_by, RDFS.range, reviewer)) # A Reviewer (who is an Author)

reviewer_assigned_by = EX.reviewerAssignedBy

g.add((reviewer_assigned_by, RDF.type, RDF.Property))
g.add((reviewer_assigned_by, RDFS.label, Literal("reviewer assigned by")))
g.add((reviewer_assigned_by, RDFS.domain, reviewer)) 
g.add((reviewer_assigned_by, RDFS.range, assigner)) 

# Additional properties for roles
is_chair_of = EX.isChairOf
is_editor_of = EX.isEditorOf

g.add((is_chair_of, RDF.type, RDF.Property))
g.add((is_chair_of, RDFS.label, Literal("is chair of")))
g.add((is_chair_of, RDFS.domain, conference_chair))
g.add((is_chair_of, RDFS.range, conference)) 

g.add((is_editor_of, RDF.type, RDF.Property))
g.add((is_editor_of, RDFS.label, Literal("is editor of")))
g.add((is_editor_of, RDFS.domain, journal_editor))
g.add((is_editor_of, RDFS.range, journal))

# --- Output the TBOX in Turtle format ---
print("\n--- RDFS TBOX in Turtle Format ---")
#print(g.serialize(format="turtle"))

# Save to a file
file_path = "research_publication_tbox.ttl"
g.serialize(destination=file_path, format="turtle")
print(f"Ontology saved to {file_path}")
