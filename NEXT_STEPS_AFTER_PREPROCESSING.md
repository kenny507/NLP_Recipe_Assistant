# What to Do After Preprocessing

After running `python src/data_processing/preprocess.py`, here's what to do next:

## Step 2: Rebuild Indices ⚙️

Rebuild both retrieval indices so they use your updated chunks with correct sources:

```bash
python src/retrieval/build_indices.py
```

### What This Does:
1. **Builds BM25 Index** (~5-10 minutes)
   - Keyword-based retrieval (no API calls needed)
   - Fast to build

2. **Builds Embedding Index** (~30-60 minutes for large datasets)
   - Semantic similarity retrieval
   - Uses OpenAI API (requires API key)
   - Progress is saved periodically - you can resume if interrupted

### Output:
- BM25 index: `data/indices/bm25_retriever.pkl`
- Embedding index: `data/indices/embedding_retriever.pkl` + `.faiss` + `_embeddings.npy`
- Chunks copy: `data/indices/bm25_retriever_chunks.json` and `embedding_retriever_chunks.json`

---

## Step 3: (Optional) Verify Sources ✅

Check that sources are correct:

```bash
python scripts/check_chunk_sources.py
```

Or quickly check:
```bash
python -c "import json; chunks = json.load(open('data/processed/all_chunks.json', 'r', encoding='utf-8')); sources = {}; [sources.update({c.get('source', 'unknown'): sources.get(c.get('source', 'unknown'), 0) + 1}) for c in chunks[:10000]]; print('Source distribution:', dict(sources))"
```

You should see multiple sources: RecipeNLG, Food.com, AllRecipes, etc.

---

## Step 4: Test Your App 🚀

Restart your Streamlit app to see the updated sources:

```bash
python -m streamlit run src/app/streamlit_app.py
```

You should now see correct source labels for all recipes!

---

## Summary

```bash
# 1. Preprocessing (DONE ✅)
python src/data_processing/preprocess.py

# 2. Rebuild Indices (NEXT STEP ⚙️)
python src/retrieval/build_indices.py

# 3. Test App (AFTER INDICES DONE)
python -m streamlit run src/app/streamlit_app.py
```

That's it! 🎉

