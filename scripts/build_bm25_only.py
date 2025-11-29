"""
Build only BM25 index (fast, no API cost).
Use this to test the system before building expensive embedding indices.
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

import json
import yaml
from src.retrieval.bm25_retriever import BM25Retriever
from dotenv import load_dotenv

load_dotenv()


def main():
    """Build only BM25 index."""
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
        chunks = json.load(f)
    
    print(f"Loaded {len(chunks)} chunks")
    
    # Build BM25 index only
    print("\n" + "="*50)
    print("Building BM25 index (keyword-based retrieval)...")
    print("="*50)
    print("This is fast and doesn't require API calls.")
    
    bm25_retriever = BM25Retriever(chunks)
    bm25_path = index_dir / "bm25_retriever.pkl"
    bm25_retriever.save(str(bm25_path))
    print(f"\n✅ BM25 index saved to {bm25_path}")
    print("\nYou can now test the system with:")
    print("  python src/app/main.py --method bm25 --query 'your question here'")
    print("\nLater, build embeddings for hybrid retrieval:")
    print("  python src/retrieval/build_indices.py")


if __name__ == "__main__":
    main()




