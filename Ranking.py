import json
import math
import re
from collections import defaultdict

# Load inverted index
with open("inverted_index.json", "r") as f:
    data = json.load(f)  # convert it to python dictionary term-> docs list

# Calculate document frequency for each term and total documents
doc_freq = {}
all_docs = set()

# Build the search index in the format your search function expects
search_index = {}  # {"term": {"doc_name": frequency, "doc2_name": frequency2}}

for term, docs_list in data.items():  # loop through each term to create
    term_dict = {}  # temporary dictionary for current term
    for doc_info in docs_list:
        # Extract document name from URL
        doc_url = doc_info["doc_id"]
        doc_name = doc_url.split("/")[-1]  # -1 take the last element
        if not doc_name:  # Handle Main_Page (empty string after split)
            doc_name = "Main_Page"

        # Store frequency for this term in this document
        term_dict[doc_name] = doc_info["frequency"]
        all_docs.add(doc_name)

    search_index[term] = term_dict
    doc_freq[term] = len(term_dict)  # How many documents contain this term

total_docs = len(all_docs)

print(f"Total documents: {total_docs}")
print(f"Total terms: {len(search_index)}")
print()


def search(query):
    """Simple search function"""
    # Split query into words
    query = query.lower()
    query = re.sub(r"[^\w\s]", "", query)
    terms = query.split()
    # Remove common stopwords
    stopwords = {"a", "an", "and", "the", "of", "to", "in", "for", "on", "with", "is"}
    terms = [t for t in terms if t not in stopwords]

    print(f"Search terms: {terms}")

    # Calculate scores
    scores = defaultdict(float)

    for term in terms:
        if term in search_index:
            # Calculate IDF
            idf = math.log10(total_docs / doc_freq[term])
            print(
                f"  Term '{term}': IDF = {idf:.4f} (appears in {doc_freq[term]} docs)"
            )

            # For each document with this term
            for doc, tf in search_index[term].items():
                # Calculate TF (log normalization)
                tf_weight = 1 + math.log10(tf) if tf > 0 else 0

                # Add to score
                scores[doc] += tf_weight * idf
        else:
            print(f"  Term '{term}': NOT FOUND in index")

    # Sort and return
    return sorted(scores.items(), key=lambda x: x[1], reverse=True)


# ========== إضافة حفظ inverted index ==========
print("\n" + "=" * 60)
print("Saving inverted index to file...")
print("=" * 60)

# حفظ inverted index في ملف جديد بصيغة صحيحة
with open("inverted_index_clean.json", "w", encoding="utf-8") as f:
    json.dump(data, f, ensure_ascii=False, indent=2)

print(f"[✓] Saved inverted index to 'inverted_index_clean.json'")
print(f"[✓] Total terms: {len(data)}")

# ========== البحث ==========
# Search
results = search("termshidden")

# Display results
print(f"\n{'Rank':<6} {'Document':<40} {'Score':<10}")
print("-" * 60)
for i, (doc, score) in enumerate(results[:10], 1):
    print(f"{i:<6} {doc:<40} {score:<10.4f}")
print(f"\nTotal matching documents: {len(results)}")

# Try a search that might actually find something
print("\n" + "=" * 60)
print("Try searching for existing terms:")
print("=" * 60)

# Search for 'beyoncé' since it exists in your index
results2 = search("beyoncé")

print(f"\n{'Rank':<6} {'Document':<40} {'Score':<10}")
print("-" * 60)
for i, (doc, score) in enumerate(results2[:10], 1):
    print(f"{i:<6} {doc:<40} {score:<10.4f}")
