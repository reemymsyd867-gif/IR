# Information Retrieval Project

## Team Members
-  يمنى   - Module 1: Web Crawler
-  سهيلة  - Module 2: Indexing
-   ندى   - Module 3: Ranking (Scoring)
-   ريم   - Module 4: Retrieval

## Features Implemented
- ✅ Web crawler (3000+ documents from Wikipedia)
- ✅ Inverted index with term positions
- ✅ TF-IDF scoring for ranking
- ✅ Wildcard queries (* and ?)
- ✅ Stopwords removal & stemming (Porter)
- ✅ Interactive search interface

### Sample Output:
Query: "comput*"
- Found 356 matching documents
-[Top Result Details] Document: Generative_AI
  - 'computing2025': +2.6990
  - 'computing2023': +2.6990
  - 'computinghidden': +2.6990
  - 'comput': +0.3685
  - 'computing2024': +2.6990

Query: "*ing"  
- Found 433 matching documents
- [Top Result Details] Document: Beyoncé
  - 'fulfilling': +2.2218
  - 'ring': +2.2038
  - 'wing': +1.7070
  - 'bling': +2.6021
  - 'designerssing': +2.6990

### Statistics:
- Documents indexed: 500
- Unique terms: 98,678
- Stopwords: 28
- Index size: 387M


## How to Run
```bash
python retrieval.py