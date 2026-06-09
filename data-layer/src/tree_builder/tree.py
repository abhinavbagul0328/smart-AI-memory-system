import pandas as pd
from typing import Dict, Any, Optional
from .entropy import get_column_entropies

class TreeNode:
    def __init__(self, path: Dict[str, str], df_slice: pd.DataFrame, depth: int):
        """
        Represents a node in the structured data tree.
        """
        self.path = path  # e.g. {"Grade": "Grade 3", "Gender": "Female"}
        self.df_slice = df_slice  # The actual data partition (for POC purposes)
        self.depth = depth
        
        self.is_leaf = False
        self.split_column: Optional[str] = None
        self.children: Dict[str, 'TreeNode'] = {}
        
        # We can generate a unique node ID based on the path
        self.node_id = "_".join([f"{str(v).replace(' ', '')}" for v in path.values()]) if path else "root"
        
    def to_dict(self) -> Dict[str, Any]:
        """Convert tree to dictionary for visualization."""
        if self.is_leaf:
            return {
                "id": self.node_id,
                "path": self.path,
                "is_leaf": True,
                "row_count": len(self.df_slice)
            }
        
        return {
            "id": self.node_id,
            "path": self.path,
            "split_column": self.split_column,
            "is_leaf": False,
            "children": {val: child.to_dict() for val, child in self.children.items()}
        }

class EntropyTreeBuilder:
    def __init__(self, max_depth: int = 5, min_samples_split: int = 5):
        self.max_depth = max_depth
        self.min_samples_split = min_samples_split
        
    def build(self, df: pd.DataFrame, current_path: Dict[str, str] = None, depth: int = 0) -> TreeNode:
        if current_path is None:
            current_path = {}
            
        node = TreeNode(path=current_path, df_slice=df, depth=depth)
        
        # Stopping conditions
        if depth >= self.max_depth or len(df) <= self.min_samples_split:
            node.is_leaf = True
            return node
            
        # Get entropies, excluding columns we have already split on
        available_cols = [c for c in df.columns if c not in current_path.keys()]
        if not available_cols:
            node.is_leaf = True
            return node
            
        # We only pass the available columns to entropy calculation to save time
        entropies = get_column_entropies(df[available_cols])
        
        # Filter out infinite entropies (high cardinality)
        valid_entropies = {k: v for k, v in entropies.items() if v != float('inf')}
        
        if not valid_entropies:
            # No valid columns left to split on
            node.is_leaf = True
            return node
            
        # Pick the column with the MINIMUM entropy
        best_col = min(valid_entropies, key=valid_entropies.get)
        
        # If the best column has 0 entropy, it means all values are the same.
        # This shouldn't happen often if we exclude already split columns, 
        # but if it does, it's not a useful split.
        if valid_entropies[best_col] == 0.0:
            node.is_leaf = True
            return node
            
        node.split_column = best_col
        
        # Split the data and recursively build children
        unique_values = df[best_col].unique()
        
        # If the best column is numeric, we might have binned it during entropy calculation,
        # but here we need to split the actual rows. For the POC, we'll assume we're splitting
        # on categorical columns primarily, or we split on exact values. 
        # A more advanced version would apply the binning logic here too.
        
        for val in unique_values:
            # Create a partition
            partition_df = df[df[best_col] == val]
            
            # Create new path
            child_path = current_path.copy()
            child_path[best_col] = str(val)
            
            # Recurse
            child_node = self.build(
                df=partition_df,
                current_path=child_path,
                depth=depth + 1
            )
            node.children[str(val)] = child_node
            
        return node
