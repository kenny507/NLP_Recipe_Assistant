"""Check source distribution in chunk files."""
import json
from pathlib import Path
from collections import Counter

def check_sources(file_path, sample_size=50000):
    """Check source distribution in a chunk file."""
    print(f"\n📊 Analyzing: {file_path.name}")
    print("-" * 60)
    
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            chunks = json.load(f)
        
        print(f"Total chunks in file: {len(chunks):,}")
        
        # Check sources
        sources = Counter()
        missing_source = 0
        
        # Sample chunks for faster analysis
        sample = chunks[:min(sample_size, len(chunks))]
        print(f"Analyzing first {len(sample):,} chunks...")
        
        for chunk in sample:
            source = chunk.get('source', None)
            if source:
                sources[source] += 1
            else:
                missing_source += 1
        
        print(f"\n✅ Source distribution:")
        for source, count in sorted(sources.items(), key=lambda x: -x[1]):
            pct = (count / len(sample)) * 100
            print(f"  {source:15} → {count:6,} chunks ({pct:5.1f}%)")
        
        if missing_source > 0:
            pct = (missing_source / len(sample)) * 100
            print(f"  {'NO SOURCE':15} → {missing_source:6,} chunks ({pct:5.1f}%)")
        
        print(f"\nTotal unique sources: {len(sources)}")
        return sources
        
    except Exception as e:
        print(f"❌ Error reading file: {e}")
        return None

if __name__ == "__main__":
    processed_dir = Path("data/processed")
    
    print("=" * 60)
    print("CHUNK SOURCE ANALYSIS")
    print("=" * 60)
    
    # Check all_chunks.json
    all_chunks_file = processed_dir / "all_chunks.json"
    if all_chunks_file.exists():
        all_sources = check_sources(all_chunks_file, sample_size=50000)
    else:
        print(f"\n❌ {all_chunks_file} not found")
    
    # Check all_chunks_sampled.json
    sampled_file = processed_dir / "all_chunks_sampled.json"
    if sampled_file.exists():
        sampled_sources = check_sources(sampled_file, sample_size=50000)
    else:
        print(f"\n❌ {sampled_file} not found")
    
    print("\n" + "=" * 60)
    print("SUMMARY")
    print("=" * 60)
    
    if all_chunks_file.exists() and sampled_file.exists():
        print("\n✅ Both files exist!")
        print("   - all_chunks.json: Contains all chunks from preprocessing")
        print("   - all_chunks_sampled.json: Sampled subset for faster processing")
        print("\n💡 The sampled file should contain chunks from all datasets")
        print("   represented in all_chunks.json (if sampling was done correctly).")

