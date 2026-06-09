import os
import chromadb
from chromadb.utils import embedding_functions
from typing import List, Dict, Any

class HybridIndexer:
    def __init__(self, db_dir: str = None, collection_name: str = "memory_partitions"):
        if db_dir is None:
            # Default to data-layer/data/chroma_db
            db_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '../../data/chroma_db'))
            
        # Ensure directory exists
        os.makedirs(db_dir, exist_ok=True)
        
        self.client = chromadb.PersistentClient(path=db_dir)
        
        # Use sentence-transformers (all-MiniLM-L6-v2 is fast and good for semantic search)
        self.embedding_fn = embedding_functions.SentenceTransformerEmbeddingFunction(
            model_name="all-MiniLM-L6-v2"
        )
        
        self.collection = self.client.get_or_create_collection(
            name=collection_name,
            embedding_function=self.embedding_fn,
            metadata={"description": "Hybrid memory partitions"}
        )

    def index_leaves(self, leaf_nodes: List[Dict[str, Any]], descriptions: List[str], file_path: str = None):
        """
        Store the semantic descriptions in the vector DB, attaching the statistical 
        fingerprints as metadata for exact matching later.
        """
        if not leaf_nodes:
            return
            
        ids = []
        documents = []
        metadatas = []
        
        for i, (leaf, desc) in enumerate(zip(leaf_nodes, descriptions)):
            # Fallback ID if not provided
            node_id = leaf.get("id") or f"node_{i}_{leaf.get('type')}"
            if file_path:
                node_id = f"{file_path}_{node_id}" # Make IDs unique per file
                # PREPEND the filename to the description so Vector DB embeds the filename!
                filename = os.path.basename(file_path)
                desc = f"Source File: {filename}. " + desc
                
            # Clean up the metadata so it only contains strings, ints, or floats
            metadata = {
                "type": leaf.get("type", "unknown"),
                "path": leaf.get("path", ""),
                "row_count": leaf.get("row_count", 0),
            }
            
            if file_path:
                metadata["file_path"] = file_path
                
            # Add text-specific metadata
            if leaf.get("type") == "text":
                metadata["topic"] = leaf.get("topic", "")
                
            ids.append(node_id)
            documents.append(desc)
            metadatas.append(metadata)
            
        print(f"Adding {len(ids)} partitions to ChromaDB...")
        
        # Add to collection (using upsert so we can re-run tests safely)
        self.collection.upsert(
            ids=ids,
            documents=documents,
            metadatas=metadatas
        )
        print("Successfully indexed!")

    def search(self, query: str, n_results: int = 3, metadata_filter: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Query the vector DB for the most relevant partition.
        Can apply metadata filters (e.g. {"type": "csv"}).
        """
        kwargs = {
            "query_texts": [query],
            "n_results": n_results
        }
        
        if metadata_filter:
            kwargs["where"] = metadata_filter
            
        results = self.collection.query(**kwargs)
        return results
