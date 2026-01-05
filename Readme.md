# Knowledge Graph Lifecycle: From Ontology to Prediction

This project demonstrates the complete end-to-end process of building and utilizing a knowledge graph for the academic research publication domain. The workflow covers:

- Initial data preprocessing  
- Formal ontology (TBOX) and instance data (ABOX) creation  
- Knowledge graph embedding (KGE) training  
- Application of these embeddings in a downstream machine learning task

---

## Repository Contents

This repository contains the scripts, notebooks, and data files necessary to replicate the entire project.

---

## Scripts

- **Preprocess.py**: Cleans, enriches, and transforms the initial raw data (`data.csv`) into a structured format suitable for ontology population (`datasetB.csv`).
- **generateReviews.py**: Helper script used by `Preprocess.py` to generate synthetic review text, adding richness to the dataset.
- **create_tbox.py**: Defines the RDFS ontology (the TBOX) for the academic domain and saves it as `research_publication_tbox.ttl`.
- **create_abox.py**: Populates the ontology with instance data (the ABOX) from `datasetB.csv`, creating the knowledge graph file `research_publication_abox.ttl`.

---

## Jupyter Notebooks

- **KGE-Author-Similarity-Analysis.ipynb**: Explores KGE embeddings and demonstrates author recommendation using vector similarity.
- **KGE-Model-Comparison.ipynb**: Trains and compares various KGE models to find the best-performing one.
- **Publication-Type-Classifier.ipynb**: Executes the final ML task — predicting a paper's publication type (Conference vs. Journal) using learned embeddings.

---

## Data Files

- **data.csv**: Initial raw dataset of academic publications.
- **datasetB.csv**: Processed and enriched dataset, output of `Preprocess.py`.
- **full_dataset.tsv**: All RDF triples exported from GraphDB after TBOX and ABOX population.
- **kge_training_triples.tsv**: Filtered triples used for KGE model training (Parts C.3 and C.4).

---

## Setup and Installation

This project requires **Python 3**. Install the required libraries using pip:

```bash
pip install pandas rdflib numpy nltk scikit-learn seaborn matplotlib jupyter pykeen
```

## NLTK Data Download

You will also need to download the NLTK data required by `generateReviews.py`. Run the following in a Python interpreter:

```python
import nltk
nltk.download('wordnet')
nltk.download('punkt')
nltk.download('averaged_perceptron_tagger')
```
## Step-by-Step Execution Workflow

Follow these steps in order to reproduce the project results.

### Step 1: Data Preprocessing
First, process the raw `data.csv` to create the structured dataset that will be used for building the knowledge graph.

Ensure `data.csv` and `generateReviews.py` are in the same directory as `Preprocess.py`.

Run the `Preprocess.py` script from your terminal:

```bash
python Preprocess.py
```

**Output:** This generates the file `datasetB.csv`, which is the primary input for the next step.

---

### Step 2: TBOX and ABOX Generation
Next, use the processed data to create the formal ontology (TBOX) and the instance data (ABOX) in the Turtle (.ttl) format.

- **Generate the TBOX:** Run the script to define the ontology schema.

  ```bash
  python create_tbox.py
  ```

  **Output:** `research_publication_tbox.ttl`

- **Generate the ABOX:** Run the script to convert the data from `datasetB.csv` into RDF triples based on the TBOX schema.

  ```bash
  python create_abox.py
  ```

  **Output:** `research_publication_abox.ttl`

---

### Step 3: GraphDB Setup and Data Export
1. **Setup GraphDB:** Create a new repository in a running GraphDB instance.
2. **Upload Files:** In the GraphDB workbench, use the "Import" -> "Upload RDF files" functionality to upload both `research_publication_tbox.ttl` and `research_publication_abox.ttl` into your repository.
3. **Export Triples:** Navigate to the "Explore" -> "SPARQL" tab. Run the following query to select all explicit triples from the graph:

   ```sparql
   SELECT ?s ?p ?o
   WHERE {
     ?s ?p ?o .
   }
   ```

4. **Save as TSV:** Download the query results as a TSV (Tab-Separated Values) file and name it `full_dataset.tsv`. This file contains all the knowledge from your graph.

---

### Step 4: KGE Model Training & Selection
Ensure you have the file `kge_training_triples.tsv`.

- **KGE-Author-Similarity-Analysis:** Open and run the cells in `KGE-Author-Similarity-Analysis.ipynb` to explore KGE embeddings and author similarity analysis.

- **KGE-Model-Comparison:** Open and run the cells in `KGE-Model-Comparison.ipynb`. This notebook uses `kge_training_triples.tsv` to systematically compare different KGE models and identify the best one for this dataset (DistMult).

---

### Step 5: Downstream ML Task
Finally, use the best KGE model to perform the downstream task of predicting paper publication types.

- **Publication-Type-Classifier:** Open and run all the cells in `Publication-Type-Classifier.ipynb`. This notebook will:
  - Train the best KGE model (DistMult) on `kge_training_triples.tsv`.
  - Use the `full_dataset.tsv` to get the ground-truth labels for the classification task.
  - Systematically compare several classifiers, tune the best one, and report its final performance on a held-out test set.



