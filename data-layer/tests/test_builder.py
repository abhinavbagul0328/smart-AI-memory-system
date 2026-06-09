import os
import sys
import pandas as pd
import json

# Add src to path so we can import
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../src')))

from tree_builder.tree import EntropyTreeBuilder

def print_ascii_tree(node, prefix="", is_last=True):
    """
    Recursively print a JSON tree node in ASCII format.
    """
    if "split_column" in node:
        label = f"[{node.get('split_column')}]"
    else:
        label = f"Leaf (rows: {node.get('row_count')})"
        
    print(prefix + ("└── " if is_last else "├── ") + label)
    
    if "children" in node:
        children = list(node["children"].items())
        for i, (key, child) in enumerate(children):
            child_is_last = (i == len(children) - 1)
            child_prefix = prefix + ("    " if is_last else "│   ")
            
            # Print the branch label (the value of the split column)
            print(child_prefix + ("└── " if child_is_last else "├── ") + f'"{key}"')
            
            # Print the child node
            print_ascii_tree(child, child_prefix + ("    " if child_is_last else "│   "), child_is_last)

def main():
    data_path = os.path.abspath(os.path.join(os.path.dirname(__file__), '../data/sample_attendance.csv'))
    
    print(f"Loading data from {data_path}...")
    df = pd.read_csv(data_path)
    
    print(f"Loaded {len(df)} rows.")
    
    # Initialize the builder
    # min_samples_split is set to 2 so it can split down to our small sample data
    builder = EntropyTreeBuilder(max_depth=4, min_samples_split=2)
    
    print("Building tree...")
    tree = builder.build(df)
    
    tree_dict = tree.to_dict()
    
    output_path = os.path.join(os.path.dirname(__file__), 'tree_output.json')
    with open(output_path, 'w') as f:
        json.dump(tree_dict, f, indent=2)
        
    print(f"\nTree JSON saved to {output_path}")
    
    print("\nVisual Tree Structure:")
    print_ascii_tree(tree_dict)

if __name__ == "__main__":
    main()
