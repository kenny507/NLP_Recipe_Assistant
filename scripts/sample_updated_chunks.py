"""
Sample chunks from all_chunks.json to create a smaller subset for faster processing.
This preserves the distribution across all datasets and sources.
"""

import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

import json
import random
from collections import defaultdict
from tqdm import tqdm

def sample_chunks(
    input_file: Path,
    output_file: Path,
    max_chunks: int = 200000,
    preserve_source_distribution: bool = True
):
    """
    Sample chunks from input file, optionally preserving source distribution.
    
    Args:
        input_file: Path to all_chunks.json
        output_file: Path to save sampled chunks
        max_chunks: Maximum number of chunks to sample
        preserve_source_distribution: If True, sample proportionally from each source
    """
    print("=" * 60)
    print("CHUNK SAMPLING TOOL")
    print("=" * 60)
    
    # Check input file
    if not input_file.exists():
        print(f"❌ Error: {input_file} not found!")
        print("   Please run preprocessing first: python src/data_processing/preprocess.py")
        return False
    
    print(f"\n📂 Input file: {input_file}")
    
    # Get file size
    file_size_gb = input_file.stat().st_size / (1024 ** 3)
    print(f"   File size: {file_size_gb:.2f} GB")
    
    # Load chunks
    print(f"\n📥 Loading chunks from {input_file.name}...")
    print("   This may take a while for large files...")
    
    try:
        with open(input_file, 'r', encoding='utf-8') as f:
            all_chunks = json.load(f)
    except MemoryError:
        print("❌ Error: File is too large to load into memory!")
        print("\n💡 Solution: Use the streaming version instead:")
        print("   python scripts/sample_updated_chunks_streaming.py")
        print("\n   The streaming version can handle very large files!")
        print("   (Make sure ijson is installed: pip install ijson)")
        return False
    except Exception as e:
        print(f"❌ Error loading file: {e}")
        return False
    
    total_chunks = len(all_chunks)
    print(f"✅ Loaded {total_chunks:,} chunks")
    
    # Check if sampling is needed
    if total_chunks <= max_chunks:
        print(f"\nℹ️  File already has {total_chunks:,} chunks (≤ {max_chunks:,})")
        print(f"   No sampling needed! You can use {input_file.name} directly.")
        return False
    
    # Analyze source distribution
    print(f"\n📊 Analyzing source distribution...")
    source_counts = defaultdict(int)
    source_chunks = defaultdict(list)
    
    for chunk in all_chunks:
        source = chunk.get('source', 'unknown')
        source_counts[source] += 1
        source_chunks[source].append(chunk)
    
    print(f"   Found {len(source_counts)} unique sources:")
    for source, count in sorted(source_counts.items(), key=lambda x: -x[1]):
        pct = (count / total_chunks) * 100
        print(f"     {source:15} → {count:8,} chunks ({pct:5.1f}%)")
    
    # Sample chunks
    print(f"\n🎲 Sampling {max_chunks:,} chunks...")
    
    if preserve_source_distribution:
        print("   Preserving source distribution (proportional sampling)...")
        sampled_chunks = []
        
        for source, chunks in source_chunks.items():
            # Calculate how many chunks to sample from this source
            source_proportion = source_counts[source] / total_chunks
            num_to_sample = int(max_chunks * source_proportion)
            
            # Ensure we don't sample more than available
            num_to_sample = min(num_to_sample, len(chunks))
            
            if num_to_sample > 0:
                sampled = random.sample(chunks, num_to_sample)
                sampled_chunks.extend(sampled)
                print(f"     {source:15} → sampled {len(sampled):,} chunks")
        
        # If we have fewer than max_chunks due to rounding, fill randomly
        if len(sampled_chunks) < max_chunks:
            remaining = max_chunks - len(sampled_chunks)
            all_sampled_ids = {id(chunk) for chunk in sampled_chunks}
            remaining_chunks = [chunk for chunk in all_chunks if id(chunk) not in all_sampled_ids]
            
            if remaining_chunks:
                additional = random.sample(remaining_chunks, min(remaining, len(remaining_chunks)))
                sampled_chunks.extend(additional)
                print(f"     Additional random chunks: {len(additional):,}")
        
        # Shuffle to mix sources
        random.shuffle(sampled_chunks)
        
    else:
        print("   Random sampling (no distribution preservation)...")
        sampled_chunks = random.sample(all_chunks, min(max_chunks, total_chunks))
    
    final_count = len(sampled_chunks)
    print(f"\n✅ Sampled {final_count:,} chunks")
    
    # Verify source distribution in sampled chunks
    sampled_source_counts = defaultdict(int)
    for chunk in sampled_chunks:
        source = chunk.get('source', 'unknown')
        sampled_source_counts[source] += 1
    
    print(f"\n📊 Sampled source distribution:")
    for source in sorted(sampled_source_counts.keys()):
        count = sampled_source_counts[source]
        pct = (count / final_count) * 100
        original_pct = (source_counts[source] / total_chunks) * 100
        print(f"     {source:15} → {count:6,} chunks ({pct:5.1f}%, original: {original_pct:5.1f}%)")
    
    # Save sampled chunks
    print(f"\n💾 Saving sampled chunks to {output_file.name}...")
    output_file.parent.mkdir(parents=True, exist_ok=True)
    
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(sampled_chunks, f, indent=2, ensure_ascii=False)
    
    output_size_gb = output_file.stat().st_size / (1024 ** 3)
    print(f"✅ Saved {final_count:,} chunks to {output_file}")
    print(f"   Output size: {output_size_gb:.2f} GB")
    print(f"   Reduction: {((1 - final_count/total_chunks) * 100):.1f}%")
    
    print("\n" + "=" * 60)
    print("✅ Sampling complete!")
    print("=" * 60)
    print(f"\n💡 Next step: Run build_indices.py")
    print(f"   python src/retrieval/build_indices.py")
    print(f"\n   It will automatically use {output_file.name} for faster processing!")
    
    return True


def main():
    """Main function."""
    from pathlib import Path
    
    processed_dir = Path("data/processed")
    input_file = processed_dir / "all_chunks.json"
    output_file = processed_dir / "all_chunks_sampled.json"
    
    # Check if input exists
    if not input_file.exists():
        print(f"❌ Error: {input_file} not found!")
        print("\n📋 Steps:")
        print("   1. Run preprocessing first:")
        print("      python src/data_processing/preprocess.py")
        print("   2. Then run this script again")
        return
    
    # Ask user for max chunks
    print("\n" + "=" * 60)
    print("CHUNK SAMPLING TOOL")
    print("=" * 60)
    print(f"\n📂 Input: {input_file}")
    print(f"📂 Output: {output_file}")
    
    try:
        max_chunks_input = input("\n🎯 How many chunks to sample? (default: 200000): ").strip()
        max_chunks = int(max_chunks_input) if max_chunks_input else 200000
    except ValueError:
        print("Invalid input, using default: 200000")
        max_chunks = 200000
    
    print(f"\n⚙️  Configuration:")
    print(f"   Max chunks: {max_chunks:,}")
    print(f"   Preserve source distribution: Yes")
    
    # Run sampling
    success = sample_chunks(
        input_file=input_file,
        output_file=output_file,
        max_chunks=max_chunks,
        preserve_source_distribution=True
    )
    
    if not success:
        print("\n⚠️  Sampling was not performed.")
        print("   (Either file is already small enough or there was an error)")


if __name__ == "__main__":
    main()

