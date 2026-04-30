# check_index.py
import json
import os

print("=" * 50)
print("📊 INDEX STATISTICS")
print("=" * 50)

# Check file size
file_size = os.path.getsize("inverted_index.json")
file_size_mb = file_size / (1024 * 1024)

print(f"\n📁 File: inverted_index.json")
print(f"   Size: {file_size_mb:.2f} MB")
print(f"   Bytes: {file_size:,}")

# Load and check content
print("\n[*] Loading index...")
with open("inverted_index.json", "r", encoding="utf-8") as f:
    data = json.load(f)

print(f"\n📊 Index Content:")
print(f"   Total unique terms: {len(data):,}")

# Show sample terms
sample_terms = list(data.keys())[:10]
print(f"   Sample terms: {sample_terms}")

# Count total documents across all terms
all_docs = set()
total_term_occurrences = 0

for term, docs in data.items():
    total_term_occurrences += len(docs)
    for doc in docs:
        all_docs.add(doc["doc_id"])

print(f"\n📄 Documents:")
print(f"   Total unique documents: {len(all_docs)}")
print(f"   Total term-doc pairs: {total_term_occurrences:,}")

# Average
avg_terms_per_doc = total_term_occurrences / len(all_docs) if len(all_docs) > 0 else 0
print(f"   Avg terms per document: {avg_terms_per_doc:.2f}")

print("\n" + "=" * 50)
print("✅ Index is valid and ready to use!")
print("=" * 50)
