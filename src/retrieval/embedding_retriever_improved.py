"""
Improved dense embedding-based retrieval with batching, progress saving, and error handling.
"""

import json
import pickle
import numpy as np
from typing import List, Dict, Any, Optional
from pathlib import Path
import faiss
from openai import OpenAI
import os
import time
from dotenv import load_dotenv
from tqdm import tqdm

load_dotenv()


class EmbeddingRetrieverImproved:
    """Improved dense embedding-based retriever with batching and progress saving."""
    
    def __init__(
        self, 
        chunks: List[Dict[str, Any]] = None, 
        embedding_model: str = "text-embedding-ada-002",
        batch_size: int = 100,  # OpenAI supports up to 2048, but 100 is safer
        progress_file: Optional[str] = None
    ):
        self.chunks = chunks or []
        self.embedding_model = embedding_model
        self.batch_size = batch_size
        self.client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
        self.index = None
        self.embeddings = None
        self.progress_file = progress_file
        
        if chunks:
            self._build_index()
    
    def _get_embeddings_batch(self, texts: List[str], max_retries: int = 3) -> List[np.ndarray]:
        """Get embeddings for a batch of texts with retry logic."""
        for attempt in range(max_retries):
            try:
                response = self.client.embeddings.create(
                    model=self.embedding_model,
                    input=texts
                )
                return [np.array(item.embedding, dtype=np.float32) for item in response.data]
            except Exception as e:
                if attempt < max_retries - 1:
                    wait_time = (2 ** attempt) * 1  # Exponential backoff
                    print(f"Error getting embeddings (attempt {attempt + 1}/{max_retries}): {e}")
                    print(f"Retrying in {wait_time} seconds...")
                    time.sleep(wait_time)
                else:
                    print(f"Failed after {max_retries} attempts: {e}")
                    # Return zero embeddings as fallback
                    return [np.zeros(1536, dtype=np.float32) for _ in texts]
        return [np.zeros(1536, dtype=np.float32) for _ in texts]
    
    def _save_progress(self, embeddings: List[np.ndarray], processed_count: int):
        """Save progress to resume later if needed."""
        if not self.progress_file:
            return
        
        progress_data = {
            'embeddings': [emb.tolist() for emb in embeddings],
            'processed_count': processed_count,
            'total_chunks': len(self.chunks)
        }
        
        with open(self.progress_file, 'w') as f:
            json.dump(progress_data, f)
    
    def _load_progress(self) -> Optional[tuple]:
        """Load progress if resuming."""
        if not self.progress_file or not Path(self.progress_file).exists():
            return None
        
        try:
            with open(self.progress_file, 'r') as f:
                progress_data = json.load(f)
            
            embeddings = [np.array(emb, dtype=np.float32) for emb in progress_data['embeddings']]
            processed_count = progress_data['processed_count']
            
            print(f"Resuming from chunk {processed_count}/{progress_data['total_chunks']}")
            return embeddings, processed_count
        except Exception as e:
            print(f"Error loading progress: {e}")
            return None
    
    def _build_index(self):
        """Build FAISS index from chunks with batching and progress saving."""
        print("Building embedding index...")
        print(f"Processing {len(self.chunks)} chunks in batches of {self.batch_size}")
        print("This may take a while for large datasets...")
        
        # Try to resume from previous progress
        embeddings_list = []
        start_idx = 0
        
        if self.progress_file:
            progress = self._load_progress()
            if progress:
                embeddings_list, start_idx = progress
                print(f"Resuming from chunk {start_idx}")
        
        # Process in batches
        with tqdm(total=len(self.chunks), initial=start_idx, desc="Generating embeddings") as pbar:
            for i in range(start_idx, len(self.chunks), self.batch_size):
                batch_end = min(i + self.batch_size, len(self.chunks))
                batch_chunks = self.chunks[i:batch_end]
                batch_texts = [chunk['text'] for chunk in batch_chunks]
                
                # Get embeddings for this batch
                batch_embeddings = self._get_embeddings_batch(batch_texts)
                embeddings_list.extend(batch_embeddings)
                
                # Update progress
                pbar.update(len(batch_chunks))
                
                # Save progress periodically (every 1000 chunks)
                if (i + self.batch_size) % 1000 < self.batch_size and self.progress_file:
                    self._save_progress(embeddings_list, batch_end)
                
                # Small delay to avoid rate limits
                time.sleep(0.1)
        
        print(f"\nConverting to numpy array...")
        self.embeddings = np.array(embeddings_list, dtype=np.float32)
        
        print("Building FAISS index...")
        dimension = self.embeddings.shape[1]
        self.index = faiss.IndexFlatL2(dimension)
        self.index.add(self.embeddings)
        
        print(f"FAISS index built with {len(self.chunks)} chunks")
        
        # Clean up progress file if successful
        if self.progress_file and Path(self.progress_file).exists():
            Path(self.progress_file).unlink()
            print("Progress file cleaned up")
    
    def retrieve(self, query: str, top_k: int = 5) -> List[Dict[str, Any]]:
        """Retrieve top-k chunks for a query."""
        if not self.index:
            raise ValueError("Index not built. Load chunks first.")
        
        # Get query embedding
        query_embeddings = self._get_embeddings_batch([query])
        query_embedding = query_embeddings[0].reshape(1, -1)
        
        # Search
        distances, indices = self.index.search(query_embedding, top_k)
        
        # Return chunks with scores
        results = []
        for idx, dist in zip(indices[0], distances[0]):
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
        print(f"Saving chunks to {chunks_file}...")
        with open(chunks_file, 'w', encoding='utf-8') as f:
            json.dump(self.chunks, f, indent=2, ensure_ascii=False)
        
        # Save FAISS index
        index_file = file_path.replace('.pkl', '.faiss')
        print(f"Saving FAISS index to {index_file}...")
        faiss.write_index(self.index, index_file)
        
        # Save embeddings
        embeddings_file = file_path.replace('.pkl', '_embeddings.npy')
        print(f"Saving embeddings to {embeddings_file}...")
        np.save(embeddings_file, self.embeddings)
        
        # Save metadata
        metadata = {
            'embedding_model': self.embedding_model,
            'num_chunks': len(self.chunks)
        }
        with open(file_path, 'wb') as f:
            pickle.dump(metadata, f)
        
        print("All files saved successfully!")
    
    def load(self, file_path: str):
        """Load embedding retriever from disk."""
        # Load metadata
        with open(file_path, 'rb') as f:
            metadata = pickle.load(f)
        
        self.embedding_model = metadata['embedding_model']
        
        # Load chunks
        chunks_file = file_path.replace('.pkl', '_chunks.json')
        with open(chunks_file, 'r', encoding='utf-8') as f:
            self.chunks = json.load(f)
        
        # Load FAISS index
        index_file = file_path.replace('.pkl', '.faiss')
        self.index = faiss.read_index(index_file)
        
        # Load embeddings
        embeddings_file = file_path.replace('.pkl', '_embeddings.npy')
        self.embeddings = np.load(embeddings_file)

