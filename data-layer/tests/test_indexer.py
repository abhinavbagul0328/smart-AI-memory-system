import os
import sys
import json

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../src')))

from indexer.fingerprint import FingerprintGenerator
from indexer.chroma_store import HybridIndexer

def load_json(filepath):
    if not os.path.exists(filepath):
        print(f"File not found: {filepath}")
        return None
    with open(filepath, 'r') as f:
        return json.load(f)

def main():
    csv_tree_path = os.path.join(os.path.dirname(__file__), 'tree_output.json')
    text_tree_path = os.path.join(os.path.dirname(__file__), 'text_tree_output.json')
    
    csv_tree = load_json(csv_tree_path)
    text_tree = load_json(text_tree_path)
    
    all_leaves = []
    
    if csv_tree:
        print("Extracting fingerprints from CSV tree...")
        csv_leaves = FingerprintGenerator.extract_leaves(csv_tree, tree_type="csv")
        all_leaves.extend(csv_leaves)
        print(f"Found {len(csv_leaves)} CSV partitions.")
        
    if text_tree:
        print("Extracting fingerprints from Text tree...")
        text_leaves = FingerprintGenerator.extract_leaves(text_tree, tree_type="text")
        all_leaves.extend(text_leaves)
        print(f"Found {len(text_leaves)} Text partitions.")
        
    if not all_leaves:
        print("No trees found to index. Run test_builder.py and test_text_builder.py first.")
        return
        
    # Generate descriptions
    print("Generating AI descriptions for partitions...")
    descriptions = [FingerprintGenerator.generate_ai_description(leaf) for leaf in all_leaves]
    
    # Initialize indexer
    print("Initializing ChromaDB (this might download a small embedding model the first time)...")
    indexer = HybridIndexer()
    
    # Index
    indexer.index_leaves(all_leaves, descriptions)
    
    # Let's test some queries
    print("\n--- Testing Vector Search ---")
    
    queries = [
        "Where can I find data about male students in tier 1 colleges with 0 backlogs?",
        "Do we have any text about space exploration and supernovas?",
        "Where is the data about cybersecurity and blockchain?"
    ]
    
    for q in queries:
        print(f"\nQuery: '{q}'")
        results = indexer.search(q, n_results=1)
        
        if results['documents'] and results['documents'][0]:
            print(f"Top Match Path: {results['metadatas'][0][0]['path']}")
            print(f"Match Description: {results['documents'][0][0]}")
            print(f"Distance Score: {results['distances'][0][0]:.4f}")
        else:
            print("No matches found.")

if __name__ == "__main__":
    main()
