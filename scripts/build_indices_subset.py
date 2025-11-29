"""
Build indices with a subset of chunks for testing.
Useful for testing before processing the full dataset.
"""

import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

import json
import yaml
from src.retrieval.bm25_retriever import BM25Retriever
from src.retrieval.embedding_retriever_improved import EmbeddingRetrieverImproved
from dotenv import load_dotenv

load_dotenv()


def main():
    """Build indices with a subset of chunks."""
    # Load config
    with open('config.yaml', 'r') as f:
        config = yaml.safe_load(f)
    
    processed_dir = Path(config['data']['processed_dir'])
    index_dir = Path(config['data']['index_dir'])
    index_dir.mkdir(parents=True, exist_ok=True)
    
    # Load chunks
    chunks_file = processed_dir / "all_chunks.json"
    if not chunks_file.exists():
        print(f"Error: {chunks_file} not found. Please run preprocessing first.")
        return
    
    print(f"Loading chunks from {chunks_file}...")
    with open(chunks_file, 'r', encoding='utf-8') as f:
        all_chunks = json.load(f)
    
    print(f"Loaded {len(all_chunks)} total chunks")
    
    # Use subset for testing (first 10,000 chunks)
    subset_size = 10000
    chunks = all_chunks[:subset_size]
    print(f"Using subset of {len(chunks)} chunks for testing")
    
    # Build BM25 index
    print("\n" + "="*50)
    print("Building BM25 index...")
    print("="*50)
    bm25_retriever = BM25Retriever(chunks)
    bm25_path = index_dir / "bm25_retriever.pkl"
    bm25_retriever.save(str(bm25_path))
    print(f"BM25 index saved to {bm25_path}")
    
    # Build embedding index
    print("\n" + "="*50)
    print("Building embedding index (subset)...")
    print("="*50)
    print("This will use OpenAI API credits but much faster with subset.")
    
    progress_file = index_dir / "embedding_progress.json"
    embedding_retriever = EmbeddingRetrieverImproved(
        chunks,
        embedding_model=config['openai']['embedding_model'],
        batch_size=100,
        progress_file=str(progress_file)
    )
    embedding_path = index_dir / "embedding_retriever.pkl"
    embedding_retriever.save(str(embedding_path))
    print(f"Embedding index saved to {embedding_path}")
    
    print("\n" + "="*50)
    print("Indices built successfully!")
    print("="*50)
    print(f"\nNote: This used only {subset_size} chunks for testing.")
    print("To build with full dataset, run: python src/retrieval/build_indices.py")


if __name__ == "__main__":
    main()

