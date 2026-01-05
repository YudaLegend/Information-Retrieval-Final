import random
import nltk
from nltk.corpus import wordnet

# nltk.download('wordnet')
# nltk.download('punkt')
# nltk.download('averaged_perceptron_tagger')

# Base templates for different sentiment categories for scientific papers
positive_templates = [
    "The paper was {adj_pos}! The {noun_pos} was {adj_pos} and the {noun_pos} was {adj_pos}.",
    "{adv_pos} {adj_pos} research! The {noun_pos} {verb_pos} me from start to finish.",
    "I {adv_pos} {verb_pos} this study. The {noun_pos} was {adj_pos}.",
    "A {adj_pos} {noun_pos} with {adj_pos} {noun_pos} and {adj_pos} {noun_pos}.",
    "The {noun_pos} was {adj_pos} and the {noun_pos} was {adv_pos} {adj_pos}.",
    "What a {adj_pos} contribution! The {noun_pos} was {adj_pos} and {noun_pos} was {adj_pos}.",
    "{adj_pos} from introduction to conclusion! The {noun_pos} {adv_pos} {verb_pos}.",
    "The {noun_pos} was {adj_pos}, making it a {adj_pos} {noun_pos} to cite."
]


negative_templates = [
    "The paper was {adj_neg}. The {noun_neg} was {adj_neg} and the {noun_neg} was {adj_neg}.",
    "{adv_neg} {adj_neg}! The {noun_neg} {verb_neg} throughout the entire study.",
    "I {verb_neg} this research. The {noun_neg} was {adj_neg}.",
    "A {adj_neg} {noun_neg} with {adj_neg} {noun_neg} and {adj_neg} {noun_neg}.",
    "The {noun_neg} was {adj_neg} and the {noun_neg} was {adv_neg} {adj_neg}.",
    "What a {adj_neg} contribution! The {noun_neg} was {adj_neg} and {noun_neg} was {adj_neg}.",
    "{adj_neg} from abstract to references! The {noun_neg} {adv_neg} {verb_neg}.",
    "The {noun_neg} was {adj_neg}, making it a {adj_neg} {noun_neg} to evaluate."
]

# Word banks for different parts of speech and sentiments - adapted for scientific papers
words = {
    'adj_pos': ['insightful', 'rigorous', 'thorough', 'groundbreaking', 'innovative', 'comprehensive',
                'meticulous', 'significant', 'valuable', 'robust', 'seminal', 'cutting-edge', 
                'systematic', 'detailed', 'precise', 'elegant', 'thoughtful', 'well-designed',
                'remarkable', 'original', 'notable', 'brilliant', 'convincing', 'compelling',
                'sound', 'well-executed', 'illuminating', 'profound', 'coherent', 'well-structured'],
    
    'adj_neg': ['flawed', 'inadequate', 'superficial', 'problematic', 'weak', 'limited', 'questionable',
               'vague', 'unfocused', 'inconsistent', 'misleading', 'confusing', 'ambiguous', 'oversimplified',
               'unsupported', 'incomplete', 'biased', 'unconvincing', 'unclear', 'speculative', 'contradictory',
               'disorganized', 'imprecise', 'rudimentary', 'trivial', 'redundant', 'unoriginal', 'reductive',
               'misguided', 'irrelevant'],
    
    'adj_mixed': ['adequate', 'satisfactory', 'reasonable', 'acceptable', 'fair', 'moderate', 'partial',
                 'promising', 'preliminary', 'developing', 'uneven', 'constrained', 'conventional', 'standard',
                 'typical', 'ordinary', 'unexceptional', 'straightforward', 'basic', 'serviceable'],
    
    'noun_pos': ['methodology', 'analysis', 'findings', 'results', 'framework', 'approach', 'discussion', 
                'literature review', 'interpretation', 'data collection', 'model', 'argument', 'synthesis',
                'experiment', 'theoretical foundation', 'rationale', 'empirical evidence', 'conclusion',
                'contribution', 'insight', 'research design', 'statistical analysis', 'hypothesis testing',
                'experimental setup', 'conceptual framework', 'research question', 'sample selection'],
    
    'noun_neg': ['methodology', 'analysis', 'findings', 'results', 'framework', 'approach', 'discussion',
                'literature review', 'sample size', 'data collection', 'model', 'argument', 'conclusion',
                'experiment', 'theoretical basis', 'reasoning', 'evidence', 'validation', 'statistical power',
                'experimental design', 'controls', 'assumptions', 'limitations', 'generalizability',
                'interpretation', 'research question', 'hypothesis'],
    
    'verb_pos': ['appreciated', 'admired', 'valued', 'respected', 'endorsed', 'validated',
                'supported', 'confirmed', 'substantiated', 'recognized', 'acknowledged', 'commended',
                'approved', 'strengthened', 'illuminated', 'clarified', 'advanced', 'enriched',
                'complemented', 'enhanced', 'expanded'],
    
    'verb_neg': ['questioned', 'criticized', 'challenged', 'disputed', 'doubted', 'undercut',
                'undermined', 'weakened', 'contradicted', 'confused', 'misrepresented', 'obscured',
                'overlooked', 'neglected', 'omitted', 'disregarded', 'misinterpreted', 'misconstrued',
                'ignored', 'misunderstood', 'oversimplified'],
    
    'adv_pos': ['rigorously', 'thoroughly', 'meticulously', 'carefully', 'significantly', 'impressively',
               'comprehensively', 'effectively', 'convincingly', 'meaningfully', 'substantially', 'notably',
               'undoubtedly', 'remarkably', 'elegantly', 'precisely', 'consistently', 'systematically',
               'intelligently', 'thoughtfully', 'expertly'],
    
    'adv_neg': ['insufficiently', 'inadequately', 'vaguely', 'unclearly', 'superficially', 'poorly',
               'problematically', 'questionably', 'inconsistently', 'misleadingly', 'ambiguously',
               'confusingly', 'incompletely', 'imprecisely', 'unconvincingly', 'negligently',
               'inappropriately', 'incorrectly', 'mistakenly', 'erroneously', 'improperly']
}

# Function to get synonyms
def get_synonyms(word, pos=None):
    synonyms = set()
    for synset in wordnet.synsets(word, pos=pos):
        for lemma in synset.lemmas():
            synonym = lemma.name().replace('_', ' ')
            if synonym != word and len(synonym) > 3:  # Avoid very short words
                synonyms.add(synonym)
    return list(synonyms)

# Enrich the word banks with synonyms
# expand_factor ensures how many synonyms we want to add for each word
def enrich_wordbank(word_dict, expand_factor=3):
    expanded_dict = {}
    for category, word_list in word_dict.items():
        expanded = set(word_list)
        
        # Set POS tag based on category prefix
        pos = None
        if category.startswith('adj'):
            pos = wordnet.ADJ
        elif category.startswith('noun'):
            pos = wordnet.NOUN
        elif category.startswith('verb'):
            pos = wordnet.VERB
        elif category.startswith('adv'):
            pos = wordnet.ADV
            
        # Get synonyms for each word
        for word in word_list:
            synonyms = get_synonyms(word, pos)
            # We get the minimum of the sample size, it just can be <= 3
            sample_size = min(expand_factor, len(synonyms))
            if sample_size > 0:
                # Here we select the synonyms that we wanna add in our list randomly
                expanded.update(random.sample(synonyms, sample_size))
        
        expanded_dict[category] = list(expanded)
    return expanded_dict

# Expand the word banks
enriched_words = enrich_wordbank(words)

# Function to generate reviews using templates
def generate_review(templates, word_dict, capitalize_first=True):
    template = random.choice(templates)
    
    # Replace placeholders with random words from appropriate categories
    for category, words_list in word_dict.items():
        while '{' + category + '}' in template:
            replacement = random.choice(words_list)
            template = template.replace('{' + category + '}', replacement, 1)
    
    # Clean up the text
    sentences = template.split('. ')
    cleaned_sentences = []
    
    for sentence in sentences:
        # Capitalize first letter
        if capitalize_first and sentence:
            sentence = sentence[0].upper() + sentence[1:]
        # Add to cleaned sentences
        cleaned_sentences.append(sentence)
    
    # Join sentences back together
    review = '. '.join(cleaned_sentences)
    
    # Fix any double spaces
    review = ' '.join(review.split())
    
    # Ensure there's a period at the end if needed
    if review and not review.endswith(('.', '!', '?')):
        review += '.'
        
    return review

# Generate a large bank of reviews
def generate_review_bank2(num_reviews=1000):
    reviews = []
    for _ in range(num_reviews):
        sentiment = random.choices(['positive', 'negative'], weights=[0.75, 0.25])[0]
        
        if sentiment == 'positive':
            review = generate_review(positive_templates, enriched_words)
        else:
            review = generate_review(negative_templates, enriched_words)
            
        reviews.append(review)
    
    return reviews

# Generate a large bank of reviews
def generate_review_bank3(num_reviews=1000):
    reviews = []
    for _ in range(num_reviews):
        sentiment = random.choices(['positive', 'negative'], weights=[0.75, 0.25])[0]
        
        if sentiment == 'positive':
            review = (generate_review(positive_templates, enriched_words),'true')
        else:
            review = (generate_review(negative_templates, enriched_words),'false')
            
        reviews.append(review)
    
    return reviews


