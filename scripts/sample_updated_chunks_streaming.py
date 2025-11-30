"""
Streaming version: Sample chunks from all_chunks.json using ijson for large files.
This version can handle files that don't fit in memory by parsing incrementally.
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

try:
    import ijson
    IJSON_AVAILABLE = True
except ImportError:
    IJSON_AVAILABLE = False
    print("⚠️  Warning: ijson not installed. Install with: pip install ijson")


def reservoir_sample_stratified(items, source_targets, pbar=None):
    """
    Stratified reservoir sampling that preserves source distribution.
    Maintains separate reservoirs for each source.
    """
    source_reservoirs = {source: [] for source in source_targets.keys()}
    source_seen = {source: 0 for source in source_targets.keys()}
    
    for item in items:
        if pbar:
            pbar.update(1)
        
        source = item.get('source', 'unknown')
        if source not in source_targets:
            continue
        
        source_seen[source] += 1
        target_size = source_targets[source]
        
        # Reservoir sampling for this source
        if len(source_reservoirs[source]) < target_size:
            source_reservoirs[source].append(item)
        else:
            # Replace with probability target_size / source_seen[source]
            j = random.randint(0, source_seen[source] - 1)
            if j < target_size:
                source_reservoirs[source][j] = item
    
    # Combine all reservoirs and shuffle
    reservoir = []
    for source, items in source_reservoirs.items():
        reservoir.extend(items)
    
    random.shuffle(reservoir)
    return reservoir, source_seen


def sample_chunks_streaming(
    input_file: Path,
    output_file: Path,
    max_chunks: int = 200000,
    preserve_source_distribution: bool = True
):
    """
    Sample chunks using streaming JSON parsing (for large files).
    """
    print("=" * 60)
    print("CHUNK SAMPLING TOOL (Streaming Version)")
    print("=" * 60)
    
    if not IJSON_AVAILABLE:
        print("\n❌ Error: ijson is required for streaming sampling!")
        print("   Install with: pip install ijson")
        return False
    
    # Check input file
    if not input_file.exists():
        print(f"❌ Error: {input_file} not found!")
        print("   Please run preprocessing first: python src/data_processing/preprocess.py")
        return False
    
    print(f"\n📂 Input file: {input_file}")
    file_size_gb = input_file.stat().st_size / (1024 ** 3)
    print(f"   File size: {file_size_gb:.2f} GB")
    
    # First pass: Count chunks and analyze sources (streaming)
    print(f"\n📊 First pass: Analyzing source distribution...")
    print("   (This may take a while for large files)")
    
    source_counts = defaultdict(int)
    total_chunks = 0
    
    try:
        with open(input_file, 'rb') as f:
            # Parse the JSON array items
            parser = ijson.items(f, 'item')
            
            for chunk in tqdm(parser, desc="Analyzing chunks"):
                source = chunk.get('source', 'unknown')
                source_counts[source] += 1
                total_chunks += 1
                
                if total_chunks % 100000 == 0:
                    print(f"   Processed {total_chunks:,} chunks...")
    
    except Exception as e:
        print(f"❌ Error reading file: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    print(f"\n✅ Analysis complete!")
    print(f"   Total chunks: {total_chunks:,}")
    print(f"   Found {len(source_counts)} unique sources:")
    
    for source, count in sorted(source_counts.items(), key=lambda x: -x[1]):
        pct = (count / total_chunks) * 100
        print(f"     {source:15} → {count:8,} chunks ({pct:5.1f}%)")
    
    # Check if sampling is needed
    if total_chunks <= max_chunks:
        print(f"\nℹ️  File already has {total_chunks:,} chunks (≤ {max_chunks:,})")
        print(f"   No sampling needed! You can use {input_file.name} directly.")
        return False
    
    # Calculate target counts per source
    source_targets = {}
    if preserve_source_distribution:
        print(f"\n🎯 Calculating target distribution for {max_chunks:,} chunks...")
        for source, count in source_counts.items():
            proportion = count / total_chunks
            target = int(max_chunks * proportion)
            source_targets[source] = target
            print(f"     {source:15} → target: {target:6,} chunks")
    
    # Second pass: Sample chunks (streaming)
    print(f"\n🎲 Second pass: Sampling chunks...")
    print("   (This will take a while for large files)")
    
    try:
        with open(input_file, 'rb') as f:
            parser = ijson.items(f, 'item')
            
            # Use progress bar
            with tqdm(total=total_chunks, desc="Sampling chunks") as pbar:
                sampled_chunks, source_seen = reservoir_sample_stratified(
                    parser,
                    source_targets,
                    pbar=pbar
                )
        
    except Exception as e:
        print(f"❌ Error sampling: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    final_count = len(sampled_chunks)
    print(f"\n✅ Sampled {final_count:,} chunks")
    
    # Verify source distribution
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
    
    # Shuffle to mix sources
    print(f"\n🔀 Shuffling sampled chunks...")
    random.shuffle(sampled_chunks)
    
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
    
    # Check if ijson is available
    if not IJSON_AVAILABLE:
        print("\n❌ ijson is required for streaming sampling!")
        print("\n📦 Installing ijson...")
        import subprocess
        try:
            subprocess.check_call([sys.executable, "-m", "pip", "install", "ijson"])
            print("✅ ijson installed! Restarting...")
            import importlib
            importlib.reload(sys.modules[__name__])
        except Exception as e:
            print(f"❌ Failed to install ijson: {e}")
            print("\nPlease install manually: pip install ijson")
            return
    
    # Ask user for max chunks
    print("\n" + "=" * 60)
    print("STREAMING CHUNK SAMPLING TOOL")
    print("=" * 60)
    print(f"\n📂 Input: {input_file}")
    print(f"📂 Output: {output_file}")
    print(f"\n💡 This version uses streaming, so it can handle very large files!")
    
    try:
        max_chunks_input = input("\n🎯 How many chunks to sample? (default: 200000): ").strip()
        max_chunks = int(max_chunks_input) if max_chunks_input else 200000
    except ValueError:
        print("Invalid input, using default: 200000")
        max_chunks = 200000
    
    print(f"\n⚙️  Configuration:")
    print(f"   Max chunks: {max_chunks:,}")
    print(f"   Preserve source distribution: Yes")
    print(f"   Method: Streaming (memory-efficient)")
    
    # Run sampling
    success = sample_chunks_streaming(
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

