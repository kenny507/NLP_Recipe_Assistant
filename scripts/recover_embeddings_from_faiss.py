"""
Recover embeddings.npy file from FAISS index.
Since FAISS stores all vectors in the index, we can extract them back to .npy format.
"""

import sys
from pathlib import Path
import numpy as np
import faiss

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

def recover_embeddings():
    """Extract embeddings from FAISS index and save as .npy file."""
    index_dir = Path("data/indices")
    faiss_file = index_dir / "embedding_retriever.faiss"
    output_file = index_dir / "embedding_retriever_embeddings.npy"
    
    if not faiss_file.exists():
        print(f"Error: FAISS index not found at {faiss_file}")
        return
    
    print(f"Loading FAISS index from {faiss_file}...")
    index = faiss.read_index(str(faiss_file))
    
    print(f"FAISS index has {index.ntotal} vectors")
    
    # Extract all vectors from FAISS index
    print("Extracting embeddings from FAISS index...")
    embeddings = index.reconstruct_n(0, index.ntotal)  # Reconstruct all vectors
    
    print(f"Extracted embeddings shape: {embeddings.shape}")
    
    # Save as .npy file
    print(f"Saving embeddings to {output_file}...")
    np.save(str(output_file), embeddings)
    
    file_size_mb = output_file.stat().st_size / (1024 * 1024)
    print(f"✓ Successfully recovered embeddings!")
    print(f"  Saved {file_size_mb:.2f} MB to {output_file}")
    print(f"  Shape: {embeddings.shape}")

if __name__ == "__main__":
    recover_embeddings()

