import argparse
import os
import json
import sys
import pandas as pd

# Add src to path so we can import modules
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

from tree_builder.tree import EntropyTreeBuilder
from tree_builder.text_tree import SemanticTextTreeBuilder
from indexer.fingerprint import FingerprintGenerator
from indexer.chroma_store import HybridIndexer

def ingest_file(file_path: str, data_type: str):
    print(f"--- Starting Ingestion for {file_path} ---")
    
    if not os.path.exists(file_path):
        print(f"Error: File {file_path} does not exist.")
        return
        
    abs_path = os.path.abspath(file_path)
    
    # 1. Build the Tree
    print("\n1. Partitioning Data (Building Tree)...")
    if data_type == 'csv':
        df = pd.read_csv(abs_path)
        builder = EntropyTreeBuilder(max_depth=5, min_samples_split=5)
        tree = builder.build(df)
        tree_dict = tree.to_dict()
    elif data_type == 'text':
        with open(abs_path, 'r', encoding='utf-8') as f:
            content = f.read()
        chunks = [chunk.strip() for chunk in content.split('\n\n') if chunk.strip()]
        builder = SemanticTextTreeBuilder(max_depth=3, min_samples_split=2, clusters_per_split=3)
        tree = builder.build(chunks)
        tree_dict = tree.to_dict()
    else:
        print("Error: Unsupported data type. Use 'csv' or 'text'.")
        return
        
    # Save the tree output alongside the file
    tree_out_path = f"{abs_path}.tree.json"
    with open(tree_out_path, 'w') as f:
        json.dump(tree_dict, f, indent=2)
    print(f"Tree saved to {tree_out_path}")
        
    # 2. Extract Fingerprints
    print("\n2. Extracting Statistical Fingerprints...")
    leaves = FingerprintGenerator.extract_leaves(tree_dict, tree_type=data_type)
    print(f"Found {len(leaves)} leaf partitions.")
    
    # 3. Generate Semantic Descriptions
    print("\n3. Generating Semantic Descriptions...")
    descriptions = [FingerprintGenerator.generate_ai_description(leaf) for leaf in leaves]
    
    # 4. Index in Vector DB
    print("\n4. Indexing into ChromaDB...")
    indexer = HybridIndexer()
    indexer.index_leaves(leaves, descriptions, file_path=abs_path)
    
    print("\n--- Ingestion Complete! ---")
    print(f"The data from {file_path} is now searchable by the AI Memory System.")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Ingest arbitrary CSV or Text files into the Smart AI Memory System.")
    parser.add_argument("--file", required=True, help="Path to the file to ingest")
    parser.add_argument("--type", required=True, choices=['csv', 'text'], help="Type of the file (csv or text)")
    
    args = parser.parse_args()
    ingest_file(args.file, args.type)
