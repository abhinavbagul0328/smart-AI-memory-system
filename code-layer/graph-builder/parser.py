import tree_sitter_python as tspython
from tree_sitter import Language, Parser
import os
import json

class PythonCodeParser:
    """
    Parses Python code using Tree-sitter to extract an Abstract Syntax Tree (AST).
    Finds classes, functions, and their docstrings to build a structural memory graph.
    """
    
    def __init__(self):
        # Initialize the Python grammar
        self.PY_LANGUAGE = Language(tspython.language())
        self.parser = Parser()
        self.parser.language = self.PY_LANGUAGE
        
    def parse_file(self, file_path: str) -> dict:
        """Parses a Python file and returns a structured dictionary of its components."""
        if not os.path.exists(file_path):
            return {"error": f"File not found: {file_path}"}
            
        with open(file_path, "rb") as f:
            code = f.read()
            
        tree = self.parser.parse(code)
        
        # We will extract classes and functions
        parsed_data = {
            "file": os.path.basename(file_path),
            "classes": [],
            "functions": []
        }
        
        self._traverse_tree(tree.root_node, code, parsed_data)
        return parsed_data
        
    def _traverse_tree(self, node, code: bytes, parsed_data: dict, current_class=None):
        """Recursively walks the AST to find classes and functions."""
        
        if node.type == "class_definition":
            class_name = self._get_child_by_type(node, "identifier", code)
            class_info = {
                "name": class_name,
                "methods": [],
                "start_line": node.start_point[0],
                "end_line": node.end_point[0]
            }
            parsed_data["classes"].append(class_info)
            
            # Recurse into the class body
            body = node.child_by_field_name("body")
            if body:
                self._traverse_tree(body, code, parsed_data, current_class=class_info)
                
            return # Avoid double counting the body by skipping default traversal for this node
            
        elif node.type == "function_definition":
            func_name = self._get_child_by_type(node, "identifier", code)
            func_info = {
                "name": func_name,
                "start_line": node.start_point[0],
                "end_line": node.end_point[0]
            }
            
            if current_class:
                current_class["methods"].append(func_info)
            else:
                parsed_data["functions"].append(func_info)
                
        # Default traversal
        for child in node.children:
            self._traverse_tree(child, code, parsed_data, current_class)

    def _get_child_by_type(self, node, node_type: str, code: bytes) -> str:
        """Helper to extract text from a specific child node type."""
        for child in node.children:
            if child.type == node_type:
                return code[child.start_byte:child.end_byte].decode("utf8")
        return "unknown"

if __name__ == "__main__":
    print("--- Code Knowledge Graph: Tree-Sitter Parser Test ---")
    
    # Test on itself
    parser = PythonCodeParser()
    result = parser.parse_file(__file__)
    
    print("\nParsed Structure:")
    print(json.dumps(result, indent=2))
