"""Check which chunk files exist and their sizes."""
from pathlib import Path
import json

processed_dir = Path("data/processed")

all_chunks_file = processed_dir / "all_chunks.json"
sampled_file = processed_dir / "all_chunks_sampled.json"

print("=" * 60)
print("CHUNK FILES STATUS")
print("=" * 60)

if all_chunks_file.exists():
    print(f"\n✅ all_chunks.json exists")
    try:
        with open(all_chunks_file, 'r', encoding='utf-8') as f:
            chunks = json.load(f)
        print(f"   Size: {len(chunks):,} chunks")
        print(f"   ✅ build_indices.py will use THIS file (ALL chunks)")
    except Exception as e:
        print(f"   ⚠️  Could not read file: {e}")
else:
    print(f"\n❌ all_chunks.json does NOT exist")
    print(f"   ⚠️  You need to run preprocessing first!")

if sampled_file.exists():
    print(f"\n✅ all_chunks_sampled.json exists")
    try:
        with open(sampled_file, 'r', encoding='utf-8') as f:
            chunks = json.load(f)
        print(f"   Size: {len(chunks):,} chunks")
        print(f"   ⚠️  build_indices.py does NOT use this file")
        print(f"   (It only uses all_chunks.json)")
    except Exception as e:
        print(f"   ⚠️  Could not read file: {e}")
else:
    print(f"\nℹ️  all_chunks_sampled.json does NOT exist")
    print(f"   (This is optional, build_indices.py doesn't use it)")

print("\n" + "=" * 60)
print("SUMMARY")
print("=" * 60)
print("\n📌 build_indices.py ALWAYS uses: all_chunks.json")
print("   It does NOT use all_chunks_sampled.json")
print("\n💡 So build_indices.py will use ALL chunks, not just 200k")
print("   (unless all_chunks.json itself only has 200k chunks)")

