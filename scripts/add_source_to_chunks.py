"""
Add source field to existing chunks based on dataset detection.
This is a quick fix for chunks that were created before the source field was added.
"""

import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

import json
from tqdm import tqdm


def detect_source_from_chunk(chunk: dict, dataset_files: list) -> str:
    """Try to detect source from chunk data."""
    # Check if recipe_id or title gives us a clue
    recipe_id = chunk.get('recipe_id', '')
    title = chunk.get('title', '').lower()
    
    # RecipeNLG typically has numeric IDs
    # Food.com/AllRecipes might have different patterns
    
    # For now, default to RecipeNLG since that's what we're using
    # You can improve this logic based on your dataset patterns
    return 'RecipeNLG'


def main():
    """Add source field to processed chunks."""
    processed_dir = Path("data/processed")
    chunks_file = processed_dir / "all_chunks.json"
    
    if not chunks_file.exists():
        print(f"Error: {chunks_file} not found.")
        return
    
    print(f"Loading chunks from {chunks_file}...")
    with open(chunks_file, 'r', encoding='utf-8') as f:
        chunks = json.load(f)
    
    print(f"Loaded {len(chunks)} chunks")
    
    # Check if source already exists
    has_source = any('source' in chunk for chunk in chunks[:100])
    if has_source:
        print("Chunks already have source field. Checking if all have it...")
        missing_source = sum(1 for chunk in chunks if 'source' not in chunk)
        if missing_source == 0:
            print("All chunks already have source field!")
            return
        print(f"Found {missing_source} chunks missing source field")
    
    # Add source field
    print("Adding source field to chunks...")
    dataset_files = list(Path("data/raw").glob("*.csv"))
    
    updated = 0
    for chunk in tqdm(chunks, desc="Processing chunks"):
        if 'source' not in chunk or chunk.get('source') == 'unknown':
            # Try to detect source
            chunk['source'] = detect_source_from_chunk(chunk, dataset_files)
            updated += 1
    
    print(f"Updated {updated} chunks with source field")
    
    # Save updated chunks
    print(f"Saving updated chunks to {chunks_file}...")
    # Save in chunks to avoid memory issues
    backup_file = chunks_file.with_suffix('.json.backup')
    if not backup_file.exists():
        print(f"Creating backup at {backup_file}...")
        import shutil
        shutil.copy2(chunks_file, backup_file)
    
    # Save updated chunks
    with open(chunks_file, 'w', encoding='utf-8') as f:
        json.dump(chunks, f, indent=2, ensure_ascii=False)
    
    print("Done! Now rebuild your indices:")
    print("  python scripts/build_indices_subset.py")


if __name__ == "__main__":
    main()

