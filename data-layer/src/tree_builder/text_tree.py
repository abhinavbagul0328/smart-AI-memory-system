import numpy as np
from typing import Dict, Any, List, Optional
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.cluster import KMeans

class TextTreeNode:
    def __init__(self, depth: int, node_id: str, texts: List[str] = None):
        self.depth = depth
        self.node_id = node_id
        self.is_leaf = False
        self.children: Dict[str, 'TextTreeNode'] = {}
        
        # In a real system, we'd store pointers/IDs. For the POC, we store the texts or just their count.
        self.texts = texts if texts is not None else []
        self.row_count = len(self.texts)
        self.topic_keywords: str = ""
        
    def to_dict(self) -> Dict[str, Any]:
        """Convert tree to dictionary for visualization."""
        if self.is_leaf:
            return {
                "id": self.node_id,
                "topic": self.topic_keywords,
                "is_leaf": True,
                "chunk_count": self.row_count,
                # "sample_text": self.texts[0][:100] + "..." if self.texts else ""
            }
        
        return {
            "id": self.node_id,
            "topic": self.topic_keywords,
            "split_column": "Topic Cluster",
            "is_leaf": False,
            "children": {val: child.to_dict() for val, child in self.children.items()}
        }

class SemanticTextTreeBuilder:
    def __init__(self, max_depth: int = 3, min_samples_split: int = 10, clusters_per_split: int = 3):
        self.max_depth = max_depth
        self.min_samples_split = min_samples_split
        self.clusters_per_split = clusters_per_split
        
    def _extract_top_keywords(self, vectorizer: TfidfVectorizer, texts: List[str], top_n: int = 3) -> str:
        """Extract top TF-IDF keywords for a cluster to serve as its label."""
        if not texts:
            return "Empty"
            
        try:
            X = vectorizer.fit_transform(texts)
            feature_array = np.array(vectorizer.get_feature_names_out())
            tfidf_sorting = np.argsort(X.toarray()).flatten()[::-1]
            top_words = feature_array[tfidf_sorting][:top_n]
            return " | ".join(top_words)
        except Exception:
            return "Mixed Topic"

    def build(self, texts: List[str], depth: int = 0, path_id: str = "Root") -> TextTreeNode:
        node = TextTreeNode(depth=depth, node_id=path_id, texts=texts)
        
        # Stopping conditions
        if depth >= self.max_depth or len(texts) <= self.min_samples_split:
            node.is_leaf = True
            
            # Simple keyword extraction for leaf
            vec = TfidfVectorizer(stop_words='english', max_features=100)
            node.topic_keywords = self._extract_top_keywords(vec, texts)
            return node
            
        # Vectorize current texts for clustering
        vectorizer = TfidfVectorizer(stop_words='english', max_features=1000)
        try:
            X = vectorizer.fit_transform(texts)
        except ValueError:
            # If vocabulary is empty (e.g. all stop words)
            node.is_leaf = True
            node.topic_keywords = "Unknown"
            return node
            
        # If we have fewer unique documents than clusters, just make it a leaf
        if X.shape[0] < self.clusters_per_split:
            node.is_leaf = True
            node.topic_keywords = self._extract_top_keywords(vectorizer, texts)
            return node
            
        # Cluster the texts
        kmeans = KMeans(n_clusters=self.clusters_per_split, random_state=42, n_init='auto')
        labels = kmeans.fit_predict(X)
        
        # Find keywords for this parent node
        node.topic_keywords = self._extract_top_keywords(vectorizer, texts)
        
        # Group texts by cluster
        clusters = {i: [] for i in range(self.clusters_per_split)}
        for text, label in zip(texts, labels):
            clusters[label].append(text)
            
        # Recursively build children
        for cluster_id, cluster_texts in clusters.items():
            if not cluster_texts:
                continue
                
            child_id = f"{path_id}_C{cluster_id}"
            
            child_node = self.build(
                texts=cluster_texts,
                depth=depth + 1,
                path_id=child_id
            )
            
            # Use the child's extracted keywords as the branch key for the dictionary
            branch_key = child_node.topic_keywords if child_node.topic_keywords else f"Cluster {cluster_id}"
            node.children[branch_key] = child_node
            
        return node
