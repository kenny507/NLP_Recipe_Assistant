# Recipe Scores Explanation

## What Are the Scores Next to Recipes?

The scores (displayed as ⭐ 0.XXX) are **relevance scores** that indicate how well each recipe matches your query. Higher scores mean better matches!

---

## How Scores Are Calculated

The score calculation depends on which retrieval method you're using:

### 1. **BM25 (Keyword-Based) Retrieval**

**Score Type:** BM25 keyword matching score

**How it works:**
- Searches for recipes containing keywords from your query
- Scores based on how many query terms appear in the recipe
- Higher score = more keyword matches

**Example:**
```
Query: "eggs and tomatoes"
Recipe 1: Contains "eggs" and "tomatoes" → Score: 0.850
Recipe 2: Contains only "eggs" → Score: 0.420
Recipe 3: Contains neither → Score: 0.000
```

**Code Location:** `src/retrieval/bm25_retriever.py`
- Uses the BM25 algorithm to calculate keyword relevance
- Scores are normalized to [0, 1] range

---

### 2. **Embedding (Semantic) Retrieval**

**Score Type:** Similarity score (converted from distance)

**How it works:**
- Converts your query to an embedding vector
- Finds recipes with similar embeddings (semantic similarity)
- Converts distance to similarity: `similarity = 1.0 / (1.0 + distance)`
- Higher score = more semantically similar

**Example:**
```
Query: "quick breakfast with eggs"
Recipe 1: "Scrambled Eggs" (semantically very similar) → Score: 0.920
Recipe 2: "Egg Salad" (somewhat similar) → Score: 0.650
Recipe 3: "Chocolate Cake" (not similar) → Score: 0.120
```

**Code Location:** `src/retrieval/embedding_retriever_improved.py` lines 213-218
```python
for idx, dist in zip(indices[0], distances[0]):
    similarity = 1.0 / (1.0 + float(dist))  # Convert distance to similarity
    results.append({
        'chunk': self.chunks[idx],
        'score': similarity
    })
```

**Score Range:** 0.0 to 1.0 (closer to 1.0 = more similar)

---

### 3. **Hybrid Retrieval** (Default)

**Score Type:** Combined score from BM25 + Embeddings

**How it works:**
1. Gets scores from both BM25 and Embedding retrievers
2. Normalizes both to [0, 1] range
3. Combines with weights: **40% BM25 + 60% Embedding**
4. Higher score = better match from both methods

**Example:**
```
Query: "healthy breakfast with eggs"

Recipe 1:
- BM25 score: 0.800 (has keywords "breakfast", "eggs")
- Embedding score: 0.900 (semantically similar)
- Combined: (0.4 × 0.800) + (0.6 × 0.900) = 0.860

Recipe 2:
- BM25 score: 0.600 (has "eggs" but not "breakfast")
- Embedding score: 0.700 (somewhat similar)
- Combined: (0.4 × 0.600) + (0.6 × 0.700) = 0.660
```

**Code Location:** `src/retrieval/hybrid_retriever.py` lines 88-93
```python
data['combined_score'] = (
    self.bm25_weight * data['bm25_score'] +      # 0.4 × BM25
    self.embedding_weight * data['embedding_score']  # 0.6 × Embedding
)
```

**Why Hybrid?**
- BM25 catches exact keyword matches
- Embeddings catch semantic similarity
- Combined = best of both worlds!

---

## Score Interpretation

### Score Ranges:

| Score Range | Meaning | Example |
|------------|---------|---------|
| **0.900 - 1.000** | Excellent match | Recipe directly answers your query |
| **0.700 - 0.899** | Good match | Recipe is relevant and useful |
| **0.500 - 0.699** | Moderate match | Recipe has some relevance |
| **0.300 - 0.499** | Weak match | Recipe is tangentially related |
| **0.000 - 0.299** | Poor match | Recipe doesn't really match |

### What to Look For:

✅ **High scores (0.7+):** These recipes are highly relevant to your query  
✅ **Top-ranked recipes:** Usually the most useful ones  
⚠️ **Lower scores (0.3-0.5):** May still be useful, but less directly relevant  

---

## Why Scores Matter

1. **Ranking:** Recipes are sorted by score (highest first)
2. **Relevance:** Higher scores = better matches to your query
3. **Transparency:** Shows why certain recipes were retrieved
4. **Quality Check:** Helps verify the retrieval system is working

---

## Example in the UI

When you see:
```
🍽️ 1. Scrambled Eggs with Tomatoes
📚 RecipeNLG  ⭐ 0.856
```

This means:
- **Recipe 1** is the best match (highest score)
- Score of **0.856** = very good match (85.6% relevance)
- It came from the **RecipeNLG** dataset

---

## Technical Details

### Score Normalization

All scores are normalized to [0, 1] range for consistency:

**BM25:** Raw BM25 scores → normalized to [0, 1]  
**Embedding:** Distance → similarity: `1.0 / (1.0 + distance)`  
**Hybrid:** Weighted combination of normalized scores

### Where Scores Come From

1. **Retrieval Step:** Each retriever calculates scores
2. **Pipeline:** Scores passed through `pipeline.query()`
3. **Generator:** Scores included in source metadata
4. **UI Display:** Scores shown next to each recipe (line 599 in `streamlit_app.py`)

---

## Summary

**The scores are relevance scores** that show how well each recipe matches your query:
- **Higher = Better match**
- **Range: 0.0 to 1.0**
- **Calculated differently** based on retrieval method:
  - BM25: Keyword matching
  - Embedding: Semantic similarity
  - Hybrid: Combined (40% BM25 + 60% Embedding)

Use scores to quickly identify the most relevant recipes for your query! 🎯

