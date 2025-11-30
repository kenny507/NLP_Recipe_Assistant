# Dataset Inclusion in all_chunks.json

## Current Status

**Currently, `all_chunks.json` only includes RecipeNLG**, not AllRecipes.

### Why?

The preprocessing script (`src/data_processing/preprocess.py`) only automatically processes these 3 datasets:

1. **RecipeNLG** - searches for files matching `*recipenlg*` ✅ (matches `RecipeNLG_dataset.csv`)
2. **Food.com** - searches for files matching `*food.com*` or `*food_com*` ❌ (no matching file)
3. **Epicurious** - searches for files matching `*epicurious*` ❌ (no matching file)

Your `allrecipes.csv` file doesn't match any of these patterns, so it's **not automatically processed**.

### What's in your chunks?

Based on checking your sampled chunks, only RecipeNLG is included.

---

## How to Include AllRecipes

I've updated the preprocessing script to automatically include AllRecipes! Here's what changed:

### Changes Made:

1. **Added AllRecipes to datasets dictionary** (line 307)
2. **Added special file matching** for AllRecipes files
3. **Updated source detection** to properly label AllRecipes recipes

### To Include AllRecipes in your chunks:

1. **Re-run preprocessing**:
   ```bash
   python src/data_processing/preprocess.py
   ```

2. This will now:
   - Process `RecipeNLG_dataset.csv` → RecipeNLG chunks
   - Process `allrecipes.csv` → AllRecipes chunks
   - Combine both into `all_chunks.json`

3. **Rebuild indices**:
   ```bash
   python src/retrieval/build_indices.py
   ```

---

## File Structure

### Your Raw Files:
- `data/raw/RecipeNLG_dataset.csv` ✅ Will be processed
- `data/raw/allrecipes.csv` ✅ Will now be processed (after update)

### Processed Files Created:
- `data/processed/recipenlg_chunks.json`
- `data/processed/allrecipes_chunks.json` (new)
- `data/processed/all_chunks.json` (combined from both)

---

## How AllRecipes is Processed

AllRecipes uses the **same format as Food.com** (CSV with similar columns), so it uses:
- `load_food_com()` function
- Automatically detects source as "AllRecipes" based on filename
- Handles multiple encodings (utf-8, latin-1, etc.)

---

## Summary

| Dataset | File | Currently Processed? | After Fix? |
|---------|------|---------------------|------------|
| RecipeNLG | `RecipeNLG_dataset.csv` | ✅ Yes | ✅ Yes |
| AllRecipes | `allrecipes.csv` | ❌ No | ✅ Yes |
| Food.com | - | ❌ No file | ❌ No |
| Epicurious | - | ❌ No file | ❌ No |

**Action needed**: Re-run preprocessing to include AllRecipes!

