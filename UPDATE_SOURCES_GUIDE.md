# Guide: Updating Recipe Sources

After fixing the source attribution code, you need to regenerate your chunks and indices with the correct sources.

## Quick Start (3 Steps)

Run these commands in sequence:

```bash
# Step 1: Re-preprocess all datasets
python src/data_processing/preprocess.py

# Step 2: Rebuild indices (BM25 + Embeddings)
python src/retrieval/build_indices.py
```

That's it! After these steps, all recipes will have correct source attribution.

---

## Detailed Steps

### Step 1: Re-run Preprocessing

This regenerates all chunks with correct source attribution:

```bash
python src/data_processing/preprocess.py
```

**What it does:**
- ✅ Processes all datasets: RecipeNLG, Food.com, AllRecipes, Epicurious, recipes_w_search_terms.csv
- ✅ Generates chunks with correct sources:
  - RecipeNLG → `source: "RecipeNLG"`
  - AllRecipes → `source: "AllRecipes"`  
  - Food.com (including recipes_w_search_terms.csv) → `source: "Food.com"`
  - Epicurious → `source: "Epicurious"`
- ✅ Creates/updates `data/processed/all_chunks.json`

**Expected time:** 10-30 minutes (depends on dataset size)

---

### Step 2: Rebuild Indices

Rebuilds both BM25 and embedding indices from the updated chunks:

```bash
python src/retrieval/build_indices.py
```

**What it does:**
- ✅ Builds BM25 index (keyword-based retrieval)
- ✅ Builds embedding index (semantic retrieval) 
- ✅ Saves indices to `data/indices/`

**Expected time:**
- BM25: ~5-10 minutes
- Embeddings: ~30-60 minutes for large datasets (depends on API rate limits)

**Note:** If you have `all_chunks_sampled.json` and want to use it, you can modify the script to load that file instead (or just use all_chunks.json for full dataset).

---

### Optional: Working with Sampled Chunks

If you want to continue using a sampled subset (e.g., 200k chunks), you can:

1. After Step 1, manually sample chunks if needed (or just use the full `all_chunks.json`)
2. The build_indices script will use whatever chunks file you point it to

The system will work with either the full dataset or a sampled subset.

---

## Verification

After completing all steps, verify sources are correct:

```bash
python -c "import json; chunks = json.load(open('data/processed/all_chunks.json', 'r', encoding='utf-8')); sources = {}; [sources.update({c.get('source', 'unknown'): sources.get(c.get('source', 'unknown'), 0) + 1}) for c in chunks[:10000]]; print('Source distribution:', sources)"
```

You should see multiple sources (RecipeNLG, Food.com, AllRecipes, Epicurious) instead of everything being RecipeNLG.

---

## After Completion

Once done, restart your Streamlit app:

```bash
python -m streamlit run src/app/streamlit_app.py
```

You should now see correct source labels for all recipes!

