# test_search.py
from knowledge.retriever import CodeRetriever

# Initialize the retriever
retriever = CodeRetriever()

# Example 1: Search for configuration-related code
print("=" * 60)
print("Searching for: 'configuration settings'")
print("=" * 60)

results = retriever.search("configuration settings", n_results=3)

for i, result in enumerate(results, 1):
    print(f"\n📄 Result {i}:")
    print(f"   File: {result['metadata']['file_path']}")
    print(f"   Lines: {result['metadata']['start_line']}-{result['metadata']['end_line']}")
    print(f"   Preview: {result['content'][:150]}...")
    print()

# Example 2: Search for logging code
print("=" * 60)
print("Searching for: 'logging and error handling'")
print("=" * 60)

results = retriever.search("logging and error handling", n_results=3)

for i, result in enumerate(results, 1):
    print(f"\n📄 Result {i}:")
    print(f"   File: {result['metadata']['file_path']}")
    print(f"   Code snippet:")
    print(f"   {result['content'][:200]}")
    print()