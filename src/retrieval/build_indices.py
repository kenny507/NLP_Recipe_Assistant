"""
Build retrieval indices from processed chunks.
"""

import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

import json
import yaml
from pathlib import Path
from src.retrieval.bm25_retriever import BM25Retriever
from src.retrieval.embedding_retriever_improved import EmbeddingRetrieverImproved
from dotenv import load_dotenv

load_dotenv()


def main():
    """Build all retrieval indices."""
    # Load config
    with open('config.yaml', 'r') as f:
        config = yaml.safe_load(f)
    
    processed_dir = Path(config['data']['processed_dir'])
    index_dir = Path(config['data']['index_dir'])
    index_dir.mkdir(parents=True, exist_ok=True)
    
    # Load chunks - prefer sampled file if it exists (for performance)
    sampled_file = processed_dir / "all_chunks_sampled.json"
    chunks_file = processed_dir / "all_chunks.json"
    
    # Check which file to use
    if sampled_file.exists():
        print(f"Found sampled chunks file: {sampled_file}")
        print(f"Using sampled chunks for faster processing...")
        chunks_file = sampled_file
    elif chunks_file.exists():
        print(f"Using full chunks file: {chunks_file}")
    else:
        print(f"Error: Neither {chunks_file} nor {sampled_file} found.")
        print("Please run preprocessing first.")
        return
    
    print(f"Loading chunks from {chunks_file}...")
    with open(chunks_file, 'r', encoding='utf-8') as f:
        chunks = json.load(f)
    
    print(f"Loaded {len(chunks):,} chunks")
    
    # Warn if using full dataset
    if chunks_file.name == "all_chunks.json" and len(chunks) > 1000000:
        print(f"\n⚠️  WARNING: You're building indices with {len(chunks):,} chunks!")
        print(f"   This will take a VERY long time and cost a lot in API credits.")
        print(f"   Estimated time: {len(chunks) / 500 * 0.05 / 60:.1f} hours")
        print(f"   Estimated cost: ${len(chunks) * 0.0001:.2f}")
        print(f"\n   Consider creating a sampled file first:")
        print(f"   - Sample chunks to ~200k for faster processing")
        print(f"   - Save as all_chunks_sampled.json")
        response = input("\n   Continue anyway? (yes/no): ")
        if response.lower() not in ['yes', 'y']:
            print("   Cancelled. Create sampled chunks first.")
            return
    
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
    print("Building embedding index...")
    print("="*50)
    print("This will take a while and use OpenAI API credits...")
    print("Progress will be saved periodically - you can resume if interrupted.")
    
    # Use improved retriever with progress saving
    progress_file = index_dir / "embedding_progress.json"
    embedding_retriever = EmbeddingRetrieverImproved(
        chunks,
        embedding_model=config['openai']['embedding_model'],
        batch_size=1000,  # Process 1000 chunks at a time (faster for large datasets)
        progress_file=str(progress_file)
    )
    embedding_path = index_dir / "embedding_retriever.pkl"
    embedding_retriever.save(str(embedding_path))
    print(f"Embedding index saved to {embedding_path}")
    
    print("\n" + "="*50)
    print("All indices built successfully!")
    print("="*50)


if __name__ == "__main__":
    main()

