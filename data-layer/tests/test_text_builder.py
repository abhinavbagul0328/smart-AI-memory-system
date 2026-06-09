import os
import sys
import json

# Add src to path so we can import
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../src')))

from tree_builder.text_tree import SemanticTextTreeBuilder

def print_ascii_tree(node, prefix="", is_last=True):
    """
    Recursively print a JSON tree node in ASCII format.
    """
    if "split_column" in node:
        label = f"[Topic: {node.get('topic')}]"
    else:
        label = f"Leaf Cluster (Topic: {node.get('topic')}, Chunks: {node.get('chunk_count')})"
        
    print(prefix + ("└── " if is_last else "├── ") + label)
    
    if "children" in node:
        children = list(node["children"].items())
        for i, (key, child) in enumerate(children):
            child_is_last = (i == len(children) - 1)
            child_prefix = prefix + ("    " if is_last else "│   ")
            
            # Print the branch label (the extracted keywords for the cluster)
            print(child_prefix + ("└── " if child_is_last else "├── ") + f'"{key}"')
            
            # Print the child node
            print_ascii_tree(child, child_prefix + ("    " if child_is_last else "│   "), child_is_last)

def main():
    data_path = os.path.abspath(os.path.join(os.path.dirname(__file__), '../data/sample_text.txt'))
    
    print(f"Loading text from {data_path}...")
    with open(data_path, 'r', encoding='utf-8') as f:
        content = f.read()
        
    # Simple chunking: split by paragraphs (double newlines)
    chunks = [c.strip() for c in content.split('\n\n') if len(c.strip()) > 20]
    
    print(f"Loaded {len(chunks)} text chunks (paragraphs).")
    
    # Initialize the builder
    # min_samples_split set high enough to stop early on our synthetic data
    builder = SemanticTextTreeBuilder(max_depth=3, min_samples_split=20, clusters_per_split=3)
    
    print("Building semantic text tree (KMeans clustering)...")
    tree = builder.build(chunks)
    
    tree_dict = tree.to_dict()
    
    output_path = os.path.join(os.path.dirname(__file__), 'text_tree_output.json')
    with open(output_path, 'w') as f:
        json.dump(tree_dict, f, indent=2)
        
    print(f"\nTree JSON saved to {output_path}")
    
    print("\nVisual Topic Tree Structure:")
    print_ascii_tree(tree_dict)

if __name__ == "__main__":
    main()
