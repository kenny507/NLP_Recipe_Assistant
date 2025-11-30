# Streaming Sampling Guide

If you get a "file is too large to load into memory" error, use the **streaming version** instead!

## Quick Fix

```bash
# Install ijson (if not already installed)
pip install ijson

# Use the streaming sampling script
python scripts/sample_updated_chunks_streaming.py
```

## What's Different?

**Regular version** (`sample_updated_chunks.py`):
- ❌ Loads entire file into memory
- ❌ Fails for very large files (>10GB)
- ✅ Faster for smaller files

**Streaming version** (`sample_updated_chunks_streaming.py`):
- ✅ Processes file incrementally (no memory issues)
- ✅ Can handle files of any size
- ✅ Uses reservoir sampling for efficiency
- ⏱️  Slightly slower but more reliable

## How It Works

The streaming version:
1. **First pass:** Counts chunks and analyzes source distribution (streaming)
2. **Second pass:** Samples chunks using reservoir sampling (streaming)
3. Saves the sampled chunks to `all_chunks_sampled.json`

## Usage

```bash
# Step 1: Install ijson (one-time)
pip install ijson

# Step 2: Run streaming sampling
python scripts/sample_updated_chunks_streaming.py

# Step 3: Build indices (will auto-use sampled file)
python src/retrieval/build_indices.py
```

## When to Use Streaming Version

Use the streaming version if:
- ✅ You get a "MemoryError" or "file too large" error
- ✅ Your `all_chunks.json` is >10GB
- ✅ You have millions of chunks (>5M)

Otherwise, the regular version is fine!

---

**Note:** The streaming version is automatically detected and suggested if the regular version fails.

