# How Dataset Sampling Works

## Answer: YES - Sampling uses chunks from ALL datasets

Here's the flow:

### Step 1: Preprocessing (`preprocess.py`)

When you run `python src/data_processing/preprocess.py`, it:

1. **Processes each dataset separately:**
   - RecipeNLG → creates chunks → adds to `all_chunks` list
   - Food.com (recipes_w_search_terms.csv) → creates chunks → adds to `all_chunks` list
   - AllRecipes → creates chunks → adds to `all_chunks` list
   - Epicurious → creates chunks → adds to `all_chunks` list (if file exists)

2. **Combines all chunks:**
   ```python
   all_chunks.extend(chunks)  # Adds chunks from each dataset
   ```

3. **Saves combined file:**
   - Creates `data/processed/all_chunks.json` containing **chunks from ALL datasets**

### Step 2: Sampling (if you use sampled chunks)

If you create a sampled file (e.g., `all_chunks_sampled.json`):

- It reads from `all_chunks.json` (which contains chunks from all datasets)
- Samples/deduplicates chunks while **preserving the distribution from all sources**
- The sampled file should contain chunks from:
  - ✅ RecipeNLG
  - ✅ Food.com (recipes_w_search_terms.csv)
  - ✅ AllRecipes
  - ✅ Epicurious (if it exists)

### What This Means

✅ **YES** - Sampling uses chunks from all datasets because:
1. `all_chunks.json` is created by combining chunks from all processed datasets
2. Any sampling happens on this combined file
3. The sampling process preserves chunks from all sources

### Current Status

Based on your files:
- `all_chunks.json` - Contains chunks from ALL datasets (after preprocessing)
- `all_chunks_sampled.json` - Should contain sampled chunks from ALL datasets

**However**, if the current `all_chunks.json` was created before you added `recipes_w_search_terms.csv` or fixed source attribution, you'll need to re-run preprocessing to include everything.

### Next Steps

To ensure all datasets are included:
1. Run `python src/data_processing/preprocess.py` - This creates `all_chunks.json` with chunks from all 3 datasets
2. If you want sampled chunks, sample from the updated `all_chunks.json`
3. Rebuild indices from the updated chunks

