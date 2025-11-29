"""
Dense embedding-based retrieval using OpenAI embeddings and FAISS.
"""

import json
import pickle
import numpy as np
from typing import List, Dict, Any
from pathlib import Path
import faiss
from openai import OpenAI
import os
from dotenv import load_dotenv

load_dotenv()


class EmbeddingRetriever:
    """Dense embedding-based retriever using OpenAI embeddings."""
    
    def __init__(self, chunks: List[Dict[str, Any]] = None, embedding_model: str = "text-embedding-ada-002"):
        self.chunks = chunks or []
        self.embedding_model = embedding_model
        self.client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
        self.index = None
        self.embeddings = None
        
        if chunks:
            self._build_index()
    
    def _get_embedding(self, text: str) -> np.ndarray:
        """Get embedding for a text."""
        try:
            response = self.client.embeddings.create(
                model=self.embedding_model,
                input=text
            )
            return np.array(response.data[0].embedding, dtype=np.float32)
        except Exception as e:
            print(f"Error getting embedding: {e}")
            return np.zeros(1536, dtype=np.float32)  # Default dimension for ada-002
    
    def _build_index(self):
        """Build FAISS index from chunks."""
        print("Building embedding index...")
        print("This may take a while for large datasets...")
        
        embeddings_list = []
        for i, chunk in enumerate(self.chunks):
            if i % 100 == 0:
                print(f"Processing chunk {i}/{len(self.chunks)}")
            embedding = self._get_embedding(chunk['text'])
            embeddings_list.append(embedding)
        
        self.embeddings = np.array(embeddings_list, dtype=np.float32)
        
        # Build FAISS index
        dimension = self.embeddings.shape[1]
        self.index = faiss.IndexFlatL2(dimension)  # L2 distance
        self.index.add(self.embeddings)
        
        print(f"FAISS index built with {len(self.chunks)} chunks")
    
    def retrieve(self, query: str, top_k: int = 5) -> List[Dict[str, Any]]:
        """Retrieve top-k chunks for a query."""
        if not self.index:
            raise ValueError("Index not built. Load chunks first.")
        
        # Get query embedding
        query_embedding = self._get_embedding(query)
        query_embedding = query_embedding.reshape(1, -1)
        
        # Search
        distances, indices = self.index.search(query_embedding, top_k)
        
        # Return chunks with scores (convert distance to similarity)
        results = []
        for idx, dist in zip(indices[0], distances[0]):
            # Convert L2 distance to similarity (higher is better)
            # Using negative distance as similarity score
            similarity = 1.0 / (1.0 + float(dist))
            results.append({
                'chunk': self.chunks[idx],
                'score': similarity
            })
        
        return results
    
    def save(self, file_path: str):
        """Save embedding retriever to disk."""
        # Save chunks
        chunks_file = file_path.replace('.pkl', '_chunks.json')
        with open(chunks_file, 'w', encoding='utf-8') as f:
            json.dump(self.chunks, f, indent=2, ensure_ascii=False)
        
        # Save FAISS index
        index_file = file_path.replace('.pkl', '.faiss')
        faiss.write_index(self.index, index_file)
        
        # Save embeddings
        embeddings_file = file_path.replace('.pkl', '_embeddings.npy')
        np.save(embeddings_file, self.embeddings)
        
        # Save metadata
        metadata = {
            'embedding_model': self.embedding_model,
            'num_chunks': len(self.chunks)
        }
        with open(file_path, 'wb') as f:
            pickle.dump(metadata, f)
    
    def load(self, file_path: str):
        """Load embedding retriever from disk."""
        print("  Loading metadata...")
        # Load metadata
        with open(file_path, 'rb') as f:
            metadata = pickle.load(f)
        
        self.embedding_model = metadata['embedding_model']
        
        # Load chunks
        print("  Loading chunks...")
        chunks_file = file_path.replace('.pkl', '_chunks.json')
        with open(chunks_file, 'r', encoding='utf-8') as f:
            self.chunks = json.load(f)
        
        # Load FAISS index
        print("  Loading FAISS index...")
        index_file = file_path.replace('.pkl', '.faiss')
        self.index = faiss.read_index(index_file)
        
        # Load embeddings
        print("  Loading embeddings array...")
        embeddings_file = file_path.replace('.pkl', '_embeddings.npy')
        self.embeddings = np.load(embeddings_file)
        print("  Done!")

