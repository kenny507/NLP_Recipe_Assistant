"""
Hybrid retrieval combining BM25 and dense embeddings.
"""

from typing import List, Dict, Any
from src.retrieval.bm25_retriever import BM25Retriever
from src.retrieval.embedding_retriever import EmbeddingRetriever
import numpy as np


class HybridRetriever:
    """Hybrid retriever combining BM25 and embedding-based retrieval."""
    
    def __init__(
        self,
        bm25_retriever: BM25Retriever,
        embedding_retriever: EmbeddingRetriever,
        bm25_weight: float = 0.4,
        embedding_weight: float = 0.6
    ):
        self.bm25_retriever = bm25_retriever
        self.embedding_retriever = embedding_retriever
        self.bm25_weight = bm25_weight
        self.embedding_weight = embedding_weight
        
        # Normalize weights
        total_weight = bm25_weight + embedding_weight
        self.bm25_weight /= total_weight
        self.embedding_weight /= total_weight
    
    def _normalize_scores(self, results: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Normalize scores to [0, 1] range."""
        if not results:
            return results
        
        scores = [r['score'] for r in results]
        min_score = min(scores)
        max_score = max(scores)
        
        if max_score == min_score:
            # All scores are the same
            for result in results:
                result['score'] = 1.0
        else:
            # Normalize
            for result in results:
                result['score'] = (result['score'] - min_score) / (max_score - min_score)
        
        return results
    
    def retrieve(self, query: str, top_k: int = 5) -> List[Dict[str, Any]]:
        """Retrieve top-k chunks using hybrid approach."""
        # Get results from both retrievers
        bm25_results = self.bm25_retriever.retrieve(query, top_k=top_k * 2)
        embedding_results = self.embedding_retriever.retrieve(query, top_k=top_k * 2)
        
        # Normalize scores
        bm25_results = self._normalize_scores(bm25_results)
        embedding_results = self._normalize_scores(embedding_results)
        
        # Combine results
        chunk_scores = {}
        
        # Add BM25 scores
        for result in bm25_results:
            chunk_id = result['chunk']['chunk_id']
            if chunk_id not in chunk_scores:
                chunk_scores[chunk_id] = {
                    'chunk': result['chunk'],
                    'bm25_score': 0.0,
                    'embedding_score': 0.0,
                    'combined_score': 0.0
                }
            chunk_scores[chunk_id]['bm25_score'] = result['score']
        
        # Add embedding scores
        for result in embedding_results:
            chunk_id = result['chunk']['chunk_id']
            if chunk_id not in chunk_scores:
                chunk_scores[chunk_id] = {
                    'chunk': result['chunk'],
                    'bm25_score': 0.0,
                    'embedding_score': 0.0,
                    'combined_score': 0.0
                }
            chunk_scores[chunk_id]['embedding_score'] = result['score']
        
        # Calculate combined scores
        for chunk_id, data in chunk_scores.items():
            data['combined_score'] = (
                self.bm25_weight * data['bm25_score'] +
                self.embedding_weight * data['embedding_score']
            )
        
        # Sort by combined score and return top-k
        sorted_results = sorted(
            chunk_scores.values(),
            key=lambda x: x['combined_score'],
            reverse=True
        )
        
        return [
            {
                'chunk': result['chunk'],
                'score': result['combined_score'],
                'bm25_score': result['bm25_score'],
                'embedding_score': result['embedding_score']
            }
            for result in sorted_results[:top_k]
        ]

