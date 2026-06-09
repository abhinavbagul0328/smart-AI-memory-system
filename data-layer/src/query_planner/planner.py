import sys
import os
from typing import Dict, Any, List

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../../../search-engine/src')))
from engine import PartitionedSearchEngine

class MultiNodeQueryPlanner:
    """
    Orchestrates user queries by asking the Vector DB for the correct partition,
    retrieving the raw data for that partition, and dispatching it to the Search Engine.
    """
    
    def __init__(self, indexer):
        self.indexer = indexer
        self.search_engine = PartitionedSearchEngine()

    def _resolve_text_partition(self, full_tree: Dict[str, Any], path_str: str) -> List[str]:
        """
        In a real system, the vector DB would return document IDs or file offsets.
        For this POC, we walk the tree dictionary using the path string to get the text chunks.
        Path format: Root -> Topic='xyz' -> Topic='abc'
        """
        # Split path and clean up
        steps = [step.strip() for step in path_str.split("->")]
        
        current_node = full_tree
        
        # Skip 'Root' step since full_tree is the root
        for step in steps[1:]:
            # Step looks like: Topic='xyz'
            if step.startswith("Topic='") and step.endswith("'"):
                topic_val = step[7:-1]
                
                # Find this child in current_node
                children = current_node.get("children", {})
                if topic_val in children:
                    current_node = children[topic_val]
                else:
                    break
        
        # Now we are at the leaf. We don't have the raw text saved in the JSON in this POC,
        # but in a real system we would fetch it from a doc store here.
        # So we will return a special flag or the chunk count for the test script to handle.
        return current_node

    def _filter_csv_partition(self, df, path_str: str):
        """
        Filter a pandas DataFrame using the path string.
        Path format: placement_status='Placed' -> gender='Male'
        """
        if path_str == "Root" or not path_str:
            return df
            
        steps = [step.strip() for step in path_str.split("->")]
        filtered_df = df.copy()
        
        for step in steps:
            # Step looks like: column_name='value'
            if "='" in step and step.endswith("'"):
                col, val_str = step.split("='", 1)
                val = val_str[:-1]
                
                # Apply filter
                if col in filtered_df.columns:
                    # Handle nan parsing
                    if val == "nan":
                        filtered_df = filtered_df[filtered_df[col].isna()]
                    else:
                        # Simple string comparison (for POC, treating all as strings to filter)
                        filtered_df = filtered_df[filtered_df[col].astype(str) == val]
                        
        return filtered_df

    def execute_query(self, query: str, raw_df=None, text_tree_json=None, mock_text_chunks=None) -> Dict[str, Any]:
        """
        Execute an end-to-end query.
        Dynamically loads the file if file_path is found in the metadata.
        Searches the top 3 partitions and merges results to avoid semantic mismatch.
        """
        # 1. Ask Vector DB which partitions are best
        print(f"Planner: Asking Vector DB to resolve partitions for query: '{query}'")
        search_results = self.indexer.search(query, n_results=3)
        
        if not search_results['documents'] or not search_results['documents'][0]:
            return {"status": "error", "message": "No relevant partition found."}
            
        all_results = []
        best_partition = None
        
        for i in range(len(search_results['documents'][0])):
            metadata = search_results['metadatas'][0][i]
            partition_type = metadata.get('type')
            partition_path = metadata.get('path')
            file_path = metadata.get('file_path')
            
            print(f"Planner: Checking {partition_type.upper()} partition: {partition_path}")
            
            # 2. Fetch the raw data & Search
            if partition_type == "csv":
                import pandas as pd
                current_raw_df = raw_df
                if file_path and os.path.exists(file_path):
                    current_raw_df = pd.read_csv(file_path)
                    
                if current_raw_df is not None:
                    # Filter the CSV
                    partition_df = self._filter_csv_partition(current_raw_df, partition_path)
                    
                    # Send to Search Engine
                    string_cols = partition_df.select_dtypes(include=['object']).columns.tolist()
                    results = self.search_engine.search_csv(query, partition_df, string_cols)
                    if results:
                        all_results.extend(results)
                        if not best_partition: best_partition = partition_path
                
            elif partition_type == "text":
                chunks = mock_text_chunks
                if file_path and os.path.exists(file_path):
                    with open(file_path, 'r', encoding='utf-8') as f:
                        content = f.read()
                    chunks = [chunk.strip() for chunk in content.split('\n\n') if chunk.strip()]
                    
                if chunks is not None:
                    results = self.search_engine.search_text(query, chunks)
                    if results:
                        all_results.extend(results)
                        if not best_partition: best_partition = partition_path
        
        if not all_results:
            return {"status": "success", "partition": "None", "results": []}
            
        # Sort combined results by TF-IDF score
        all_results.sort(key=lambda x: x['score'], reverse=True)
        return {"status": "success", "partition": best_partition, "results": all_results}
