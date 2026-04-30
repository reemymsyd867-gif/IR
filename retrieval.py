# retrieval.py - النسخة النهائية مع تحسين wildcard
import json
import re
import math
from collections import defaultdict


class SearchEngine:
    def __init__(self, index_file="inverted_index.json"):
        # Load inverted index
        with open(index_file, "r", encoding="utf-8") as f:
            self.raw_index = json.load(f)

        # Build search index
        self.search_index = {}  # term -> {doc_name: frequency}
        self.doc_freq = {}  # term -> number of docs containing it
        self.all_docs = set()

        for term, docs_list in self.raw_index.items():
            term_dict = {}
            for doc_info in docs_list:
                doc_url = doc_info["doc_id"]
                doc_name = doc_url.split("/")[-1]
                if not doc_name:  # Handle Main_Page
                    doc_name = "Main_Page"

                # Remove URL encoding for better display
                doc_name = doc_name.replace("%C3%A9", "é").replace("%27", "'")

                term_dict[doc_name] = doc_info["frequency"]
                self.all_docs.add(doc_name)

            self.search_index[term] = term_dict
            self.doc_freq[term] = len(term_dict)

        self.total_docs = len(self.all_docs)
        self.stopwords = {
            "a",
            "an",
            "and",
            "the",
            "of",
            "to",
            "in",
            "for",
            "on",
            "with",
            "is",
            "are",
            "was",
            "were",
            "be",
            "been",
            "this",
            "that",
            "these",
            "those",
            "it",
            "they",
            "we",
            "i",
            "you",
            "he",
            "she",
            "it",
            "they",
            "them",
        }

        print(
            f"[✓] Loaded index: {self.total_docs} documents, {len(self.search_index)} terms"
        )

    def preprocess(self, text):
        """Apply preprocessing: lowercase, remove punctuation, remove stopwords"""
        text = text.lower()
        text = re.sub(r"[^\w\s]", " ", text)  # Remove punctuation
        terms = text.split()
        terms = [t for t in terms if t not in self.stopwords and len(t) > 1]
        return terms

    def expand_wildcard(self, pattern, max_terms=50):
        """Expand wildcard queries (comput*, *ing, te?t) with limit on results"""
        if not pattern or pattern == "*":
            return []

        # Convert wildcard pattern to regex
        regex_pattern = pattern.lower()
        regex_pattern = regex_pattern.replace("*", ".*")
        regex_pattern = regex_pattern.replace("?", ".")
        regex_pattern = f"^{regex_pattern}$"

        try:
            regex = re.compile(regex_pattern)
        except re.error:
            return []

        # Find matching terms in index
        matching_terms = [
            term
            for term in self.search_index.keys()
            if regex.match(term) and len(term) > 1
        ]

        # If no matches, try without the ^ and $ for partial matching
        if not matching_terms:
            regex_pattern_partial = regex_pattern.replace("^", "").replace("$", "")
            regex = re.compile(regex_pattern_partial)
            matching_terms = [
                term
                for term in self.search_index.keys()
                if regex.search(term) and len(term) > 1
            ]

        # Return only first max_terms to avoid overwhelming output
        if len(matching_terms) > max_terms:
            print(f"  [*] Found {len(matching_terms)} terms, showing first {max_terms}")

        return matching_terms[:max_terms]

    def compute_tfidf(self, term, tf):
        """Calculate TF-IDF weight for a term in a document"""
        # TF with log normalization
        tf_weight = 1 + math.log10(tf) if tf > 0 else 0

        # IDF - avoid division by zero
        doc_count = self.doc_freq.get(term, 1)
        idf = math.log10(self.total_docs / doc_count) if doc_count > 0 else 0

        return tf_weight * idf

    def search(self, query):
        """Main search function supporting normal and wildcard queries"""
        query = query.strip()
        if not query:
            return [], {}

        # Check if query contains wildcards
        if "*" in query or "?" in query:
            # Handle wildcard query
            # First, detect if entire query is a wildcard pattern
            if query.replace("*", "").replace("?", "").strip():
                # Pattern has letters
                terms = [query]  # Treat the whole pattern as one
            else:
                terms = []

            expanded_terms = []
            for term in terms:
                # Skip pure wildcards
                if term in ["*", "?", "*?", "?*"]:
                    continue
                matches = self.expand_wildcard(term)
                if matches:
                    expanded_terms.extend(matches)
            terms = list(set(expanded_terms)) if expanded_terms else []

            if not terms:
                print(f"\n[Query] '{query}' → No matching terms found")
                return [], {}
        else:
            # Normal query - preprocess
            terms = self.preprocess(query)

        if not terms:
            print(f"\n[Query] '{query}' → No valid terms after preprocessing")
            return [], {}

        print(f"\n[Query] '{query}' → Terms: {terms[:10]}")  # Show first 10 terms
        if len(terms) > 10:
            print(f"  ... and {len(terms) - 10} more terms")

        # Calculate scores
        scores = defaultdict(float)
        details = {}

        for term in terms:
            if term in self.search_index:
                idf = (
                    math.log10(self.total_docs / self.doc_freq[term])
                    if self.doc_freq[term] > 0
                    else 0
                )
                print(f"  '{term}': IDF={idf:.4f} (in {self.doc_freq[term]} docs)")

                for doc, tf in self.search_index[term].items():
                    score = self.compute_tfidf(term, tf)
                    scores[doc] += score

                    if doc not in details:
                        details[doc] = []
                    details[doc].append((term, score))
            else:
                print(f"  '{term}': NOT FOUND")

        # Sort results by score (descending)
        results = sorted(scores.items(), key=lambda x: x[1], reverse=True)

        return results, details

    def display_results(self, results, details, top_n=10):
        """Display ranked results"""
        if not results:
            print("\n[✗] No matching documents found.")
            return

        print(f"\n{'='*80}")
        print(f"{'Rank':<6} {'Document ID':<55} {'Score':<12}")
        print(f"{'='*80}")

        for i, (doc, score) in enumerate(results[:top_n], 1):
            # Truncate long document names
            doc_display = doc[:52] + "..." if len(doc) > 55 else doc
            print(f"{i:<6} {doc_display:<55} {score:<12.4f}")

        print(f"{'='*80}")
        print(f"Total matching documents: {len(results)}")

        # Show details for top result if score > 0
        if results and results[0][1] > 0:
            top_doc = results[0][0]
            print(f"\n[Top Result Details] Document: {top_doc[:50]}")
            for term, score in details[top_doc][:5]:
                print(f"  - '{term}': +{score:.4f}")

    def interactive_mode(self):
        """Run interactive search session"""
        print("\n" + "=" * 80)
        print("🔍 SEARCH ENGINE (Wikipedia Crawler)")
        print("=" * 80)
        print("Commands:")
        print("  - Normal query: 'machine learning'")
        print("  - Wildcard queries: 'comput*', '*ing', 'te?t'")
        print("  - Type 'exit' or 'quit' to stop")
        print("  - Type 'stats' to see statistics")
        print("=" * 80)

        while True:
            try:
                query = input("\n🔎 Query: ").strip()
                if query.lower() in ["exit", "quit", "q"]:
                    print("Goodbye! 👋")
                    break

                if query.lower() == "stats":
                    print(f"\n📊 Statistics:")
                    print(f"  - Total documents: {self.total_docs}")
                    print(f"  - Total unique terms: {len(self.search_index)}")
                    print(f"  - Stopwords: {len(self.stopwords)}")
                    continue

                if not query:
                    continue

                results, details = self.search(query)
                self.display_results(results, details)

            except KeyboardInterrupt:
                print("\n\nGoodbye! 👋")
                break
            except Exception as e:
                print(f"[Error] {e}")


# Run the search engine
if __name__ == "__main__":
    engine = SearchEngine("inverted_index.json")
    engine.interactive_mode()
