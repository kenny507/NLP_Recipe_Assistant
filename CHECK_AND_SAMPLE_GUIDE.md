# Check Chunks & Sample Guide

This guide walks you through checking your chunks and creating a sampled file for faster processing.

## Quick Start

Run this single script that does everything:

```bash
python scripts/sample_updated_chunks.py
```

## What It Does

1. **Checks `all_chunks.json`:**
   - Shows file size
   - Counts total chunks
   - Analyzes source distribution (RecipeNLG, Food.com, AllRecipes, etc.)

2. **Samples chunks:**
   - If you have >200k chunks, it samples down to 200k (default)
   - Preserves source distribution (proportional sampling)
   - Creates `all_chunks_sampled.json` with updated chunks

3. **Then you can build indices:**
   - `build_indices.py` will automatically use the sampled file

## Step-by-Step Workflow

### Step 1: Run the Sampling Script

```bash
python scripts/sample_updated_chunks.py
```

**What you'll see:**
- File size and chunk count
- Source distribution breakdown
- Sampling progress
- Final sampled file details

**Example output:**
```
📂 Input file: all_chunks.json
   File size: 12.45 GB
   
📥 Loading chunks...
✅ Loaded 10,600,000 chunks

📊 Analyzing source distribution...
   Found 3 unique sources:
     RecipeNLG      →  8,000,000 chunks (75.5%)
     Food.com       →  2,500,000 chunks (23.6%)
     AllRecipes     ->    100,000 chunks ( 0.9%)

🎲 Sampling 200,000 chunks...
   Preserving source distribution...

✅ Sampled 200,000 chunks
💾 Saving to all_chunks_sampled.json...
```

### Step 2: Build Indices

After sampling completes:

```bash
python src/retrieval/build_indices.py
```

It will automatically detect and use `all_chunks_sampled.json` for faster processing!

---

## Customization

You can specify a different number of chunks to sample:

When the script asks:
```
🎯 How many chunks to sample? (default: 200000):
```

Just enter your desired number (e.g., `500000` or `100000`).

---

## Why Sample?

If you have 10.6 million chunks:
- **Without sampling:** 
  - Building embeddings: ~35+ hours
  - Cost: ~$1,000+ in API credits
  - Memory issues likely

- **With sampling (200k chunks):**
  - Building embeddings: ~1-2 hours
  - Cost: ~$20 in API credits
  - Much more manageable!

---

## What Gets Preserved?

The sampling script preserves:
- ✅ Source distribution (proportional sampling from each source)
- ✅ All datasets represented (RecipeNLG, Food.com, AllRecipes, etc.)
- ✅ Correct source attribution from your updated preprocessing

---

## Summary

```bash
# Step 1: Check and sample chunks
python scripts/sample_updated_chunks.py

# Step 2: Build indices (auto-uses sampled file)
python src/retrieval/build_indices.py

# Step 3: Test your app
python -m streamlit run src/app/streamlit_app.py
```

That's it! 🎉

