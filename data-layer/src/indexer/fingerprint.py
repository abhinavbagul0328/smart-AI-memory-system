import os
import json
from typing import List, Dict, Any

class FingerprintGenerator:
    """Extracts statistical fingerprints and paths from a tree's JSON representation."""
    
    @staticmethod
    def _traverse_text_tree(node: Dict[str, Any], path: List[str], leaf_nodes: List[Dict[str, Any]]):
        """Recursively traverse a Text tree output."""
        # Check if it's a leaf
        if node.get("is_leaf"):
            leaf_nodes.append({
                "type": "text",
                "id": node.get("id"),
                "path": " -> ".join(path),
                "topic": node.get("topic"),
                "row_count": node.get("chunk_count", 0)
            })
            return
            
        # Traverse children
        children = node.get("children", {})
        for branch_val, child in children.items():
            new_path = path + [f"Topic='{branch_val}'"]
            FingerprintGenerator._traverse_text_tree(child, new_path, leaf_nodes)

    @staticmethod
    def _traverse_csv_tree(node: Dict[str, Any], path: List[str], leaf_nodes: List[Dict[str, Any]]):
        """Recursively traverse the CSV tree output."""
        if node.get("is_leaf"):
            leaf_nodes.append({
                "type": "csv",
                "id": node.get("id", "csv_node_" + str(len(leaf_nodes))),
                "path": " -> ".join(path) if path else "Root",
                "row_count": node.get("row_count", 0)
            })
            return
            
        children = node.get("children", {})
        split_col = node.get("split_column", "unknown")
        
        for branch_val, child in children.items():
            new_path = path + [f"{split_col}='{branch_val}'"]
            FingerprintGenerator._traverse_csv_tree(child, new_path, leaf_nodes)
                
    @classmethod
    def extract_leaves(cls, tree_json: Dict[str, Any], tree_type: str = "text") -> List[Dict[str, Any]]:
        leaf_nodes = []
        if tree_type == "text":
            cls._traverse_text_tree(tree_json, ["Root"], leaf_nodes)
        elif tree_type == "csv":
            cls._traverse_csv_tree(tree_json, [], leaf_nodes)
            
        return leaf_nodes

    @classmethod
    def generate_ai_description(cls, leaf_info: Dict[str, Any]) -> str:
        """
        In a full system, this would call an LLM. 
        Here, we use a programmatic template to generate the semantic label 
        that will be stored in the Vector Database.
        """
        if leaf_info["type"] == "text":
            topic = leaf_info.get("topic", "unknown topics")
            count = leaf_info.get("row_count", 0)
            path = leaf_info.get("path", "")
            return (f"This partition contains {count} unstructured text paragraphs. "
                    f"The primary keywords and topics for these paragraphs are: {topic}. "
                    f"Hierarchical Path: {path}.")
        else:
            count = leaf_info.get("row_count", 0)
            path = leaf_info.get("path", "")
            # Clean up CSV path a bit
            clean_path = path.replace(" -> ", " | ")
            return (f"This structured data partition contains {count} rows of records. "
                    f"The records conform to the following exact conditions: {clean_path}. "
                    f"Use this partition when searching for records matching these conditions.")

