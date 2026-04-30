# test_queries.py
from retrieval import SearchEngine


def run_tests():
    engine = SearchEngine("inverted_index.json")

    test_queries = [
        # Normal queries
        ("beyoncé", "Normal query - single term"),
        ("machine learning", "Normal query - multiple terms"),
        ("artificial intelligence", "Normal query - phrase"),
        # Wildcard queries
        ("comput*", "Wildcard - prefix (computer, computing, computation)"),
        ("*ing", "Wildcard - suffix (learning, programming, testing)"),
        ("te?t", "Wildcard - single char (text, test, tent)"),
        ("net*ork", "Wildcard - middle (network, netw0rk if exists)"),
        # Empty/edge cases
        ("xyzabc123", "Non-existent term"),
        ("", "Empty query"),
    ]

    print("\n" + "=" * 70)
    print("🧪 RUNNING TEST SUITE")
    print("=" * 70)

    for query, description in test_queries:
        print(f"\n{'─'*70}")
        print(f"Test: {description}")
        print(f"Query: '{query}'")
        print(f"{'─'*70}")

        results, details = engine.search(query)
        engine.display_results(results, details, top_n=5)

        input("\nPress Enter to continue...")


if __name__ == "__main__":
    run_tests()
