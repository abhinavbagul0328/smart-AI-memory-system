import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from typing import List, Dict, Any

class PartitionedSearchEngine:
    """
    A lightweight, partition-aware search engine.
    Instead of indexing the entire dataset, it builds an ephemeral in-memory index
    ONLY for the specific subset of data (partition) identified by the Vector DB.
    """
    
    def __init__(self):
        # We use TF-IDF for fast lexical matching within the partition
        self.vectorizer = TfidfVectorizer(stop_words='english')

    def search_text(self, query: str, texts: List[str], top_k: int = 3) -> List[Dict[str, Any]]:
        """
        Search within a specific partition of unstructured text chunks.
        """
        if not texts:
            return []
            
        try:
            # Build an ephemeral index for just this partition
            tfidf_matrix = self.vectorizer.fit_transform(texts)
            query_vec = self.vectorizer.transform([query])
            
            # Compute similarity
            similarities = cosine_similarity(query_vec, tfidf_matrix).flatten()
            
            # Get top K results
            top_indices = np.argsort(similarities)[::-1][:top_k]
            
            results = []
            for idx in top_indices:
                score = similarities[idx]
                if score > 0:  # Only return if there's some lexical overlap
                    results.append({
                        "score": round(float(score), 4),
                        "content": texts[idx]
                    })
                    
            # Fallback: if no matches, return a small sample so the agent sees what's inside
            if not results and texts:
                sample = texts[:min(2, len(texts))]
                for item in sample:
                    results.append({
                        "score": 0.0,
                        "content": f"[SAMPLE NO EXACT MATCH] {item}"
                    })
                    
            return results
            
        except ValueError:
            # Occurs if vocabulary is empty (e.g. only stop words)
            return []

    def search_csv(self, query: str, df_partition, text_columns: List[str], top_k: int = 3) -> List[Dict[str, Any]]:
        """
        Search within a specific partition of structured CSV data.
        It concatenates the specified text columns to perform a lexical search.
        """
        if df_partition.empty or not text_columns:
            return []
            
        import math
        def clean_dict(d):
            clean = {}
            for k, v in d.items():
                if isinstance(v, float) and math.isnan(v):
                    clean[k] = None
                else:
                    clean[k] = v
            return clean
            
        # Create a searchable string for each row
        # (e.g. combining 'company_type' and other string cols)
        row_texts = df_partition[text_columns].astype(str).agg(' '.join, axis=1).tolist()
        
        # Keep track of original indices to fetch the row later
        original_indices = df_partition.index.tolist()
        
        try:
            tfidf_matrix = self.vectorizer.fit_transform(row_texts)
            query_vec = self.vectorizer.transform([query])
            
            similarities = cosine_similarity(query_vec, tfidf_matrix).flatten()
            top_indices = np.argsort(similarities)[::-1][:top_k]
            
            results = []
            for idx in top_indices:
                score = similarities[idx]
                if score > 0:
                    real_idx = original_indices[idx]
                    row_data = clean_dict(df_partition.loc[real_idx].to_dict())
                    results.append({
                        "score": round(float(score), 4),
                        "row_data": row_data
                    })
                    
            # Fallback: if no matches, return a small sample so the agent sees what's inside
            if not results and not df_partition.empty:
                sample_df = df_partition.head(2)
                for idx, row in sample_df.iterrows():
                    row_dict = clean_dict(row.to_dict())
                    row_dict["_notice"] = "[SAMPLE NO EXACT MATCH]"
                    results.append({
                        "score": 0.0,
                        "row_data": row_dict
                    })
                    
            return results
            
        except ValueError:
            return []
