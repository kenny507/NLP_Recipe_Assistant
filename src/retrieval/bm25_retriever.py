"""
BM25-based keyword retrieval for recipes.
"""

import json
import pickle
from typing import List, Dict, Any
from pathlib import Path
from rank_bm25 import BM25Okapi
import numpy as np


class BM25Retriever:
    """BM25 keyword-based retriever."""
    
    def __init__(self, chunks: List[Dict[str, Any]] = None):
        self.chunks = chunks or []
        self.bm25 = None
        self.tokenized_chunks = None
        
        if chunks:
            self._build_index()
    
    def _tokenize(self, text: str) -> List[str]:
        """Simple tokenization."""
        return text.lower().split()
    
    def _build_index(self):
        """Build BM25 index from chunks."""
        print("Building BM25 index...")
        self.tokenized_chunks = [self._tokenize(chunk['text']) for chunk in self.chunks]
        self.bm25 = BM25Okapi(self.tokenized_chunks)
        print(f"BM25 index built with {len(self.chunks)} chunks")
    
    def retrieve(self, query: str, top_k: int = 5) -> List[Dict[str, Any]]:
        """Retrieve top-k chunks for a query."""
        if not self.bm25:
            raise ValueError("Index not built. Load chunks first.")
        
        tokenized_query = self._tokenize(query)
        scores = self.bm25.get_scores(tokenized_query)
        
        # Get top-k indices
        top_indices = np.argsort(scores)[::-1][:top_k]
        
        # Return chunks with scores
        results = []
        for idx in top_indices:
            if scores[idx] > 0:  # Only return chunks with positive scores
                results.append({
                    'chunk': self.chunks[idx],
                    'score': float(scores[idx])
                })
        
        return results
    
    def save(self, file_path: str):
        """Save BM25 retriever to disk."""
        save_data = {
            'chunks': self.chunks,
            'tokenized_chunks': self.tokenized_chunks
        }
        
        with open(file_path, 'wb') as f:
            pickle.dump(save_data, f)
        
        # Save BM25 separately (it's not easily pickleable)
        bm25_file = file_path.replace('.pkl', '_bm25.pkl')
        with open(bm25_file, 'wb') as f:
            pickle.dump(self.bm25, f)
    
    def load(self, file_path: str):
        """Load BM25 retriever from disk."""
        print("  Loading chunks and tokenized data...")
        with open(file_path, 'rb') as f:
            save_data = pickle.load(f)
        
        self.chunks = save_data['chunks']
        self.tokenized_chunks = save_data['tokenized_chunks']
        
        # Load BM25
        print("  Loading BM25 index...")
        bm25_file = file_path.replace('.pkl', '_bm25.pkl')
        with open(bm25_file, 'rb') as f:
            self.bm25 = pickle.load(f)
        print("  Done!")

