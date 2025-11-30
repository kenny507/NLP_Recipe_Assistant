# BM25 Retrieval Issue Analysis

## Problem Statement

During evaluation of the recipe assistant, we observed inconsistent retrieval performance with BM25 (keyword-based) retrieval. Specifically, queries such as "What can I cook with eggs and tomatoes" would sometimes return no results or generate responses indicating that no relevant recipes were found, despite the dataset containing recipes with these ingredients.

## Root Cause Analysis

### 1. Strict Score Filtering
The initial BM25 implementation included a strict filtering mechanism that only returned chunks with positive BM25 scores:

```python
if scores[idx] > 0:  # Only return chunks with positive scores
    results.append({...})
```

**Issue**: BM25 scores can be zero or negative when query terms don't exactly match the indexed text. This caused the retriever to return empty result sets for queries where:
- Query terms appeared in singular form but recipes used plural (e.g., "egg" vs "eggs")
- Query terms appeared in plural form but recipes used singular (e.g., "tomatoes" vs "tomato")
- Different word forms or formatting were used in the dataset

### 2. Keyword-Based Matching Limitations
BM25 is fundamentally a keyword-based retrieval method that relies on exact term matching (after tokenization). Unlike semantic embeddings, BM25 cannot:
- Handle synonymy (e.g., "eggs" and "egg" are treated as different terms)
- Understand semantic similarity (e.g., "tomato" and "tomatoes" are not recognized as related)
- Match variations in formatting or phrasing

### 3. Tokenization Limitations
The initial tokenization was simple (lowercase and split), which meant:
- No handling of singular/plural variations
- No stemming or lemmatization
- Limited normalization of punctuation and formatting

## Solution Implemented

### 1. Removed Strict Score Filtering
Modified the retrieval logic to return top-k results regardless of score:

```python
# Get top-k indices (even if scores are low/zero)
top_indices = np.argsort(scores)[::-1][:top_k]

# Return chunks with scores
# Note: We return top-k even with low scores to give LLM context
# The LLM can still work with partially relevant recipes
results = []
for idx in top_indices:
    results.append({
        'chunk': self.chunks[idx],
        'score': float(scores[idx])
    })
```

**Rationale**: Even with low BM25 scores, the retrieved chunks may still contain relevant information. The LLM can use this partial context to generate more helpful responses.

### 2. Query Expansion
Implemented query expansion to handle singular/plural variations:

```python
def _expand_query(self, query: str) -> List[str]:
    """Expand query with common variations (singular/plural)."""
    tokens = self._tokenize(query)
    expanded = []
    
    for token in tokens:
        expanded.append(token)
        # Add singular/plural variations
        if token.endswith('s') and len(token) > 3:
            # Try singular form
            singular = token[:-1]
            expanded.append(singular)
        elif not token.endswith('s') and len(token) > 2:
            # Try plural form
            plural = token + 's'
            expanded.append(plural)
    
    return expanded
```

**Rationale**: By expanding queries to include both singular and plural forms, we increase the likelihood of matching recipe text regardless of how ingredients are written.

### 3. Improved Tokenization
Enhanced tokenization to better handle punctuation:

```python
def _tokenize(self, text: str) -> List[str]:
    """Tokenize text, handling common variations."""
    tokens = text.lower().split()
    normalized = []
    for token in tokens:
        # Remove trailing punctuation but keep the word
        token = token.strip('.,!?;:()[]{}"\'')
        if token:
            normalized.append(token)
    return normalized
```

### 4. Enhanced LLM Prompt
Updated the prompt to instruct the LLM to handle ingredient variations:

```
If the recipes contain ingredients similar to what the user asked for 
(e.g., "egg" vs "eggs", "tomato" vs "tomatoes"), use those recipes
```

## Impact and Results

### Before Fix
- **Query**: "What can I cook with eggs and tomatoes"
- **BM25 Result**: Empty or very few results (score > 0 filter)
- **LLM Response**: "The provided recipes do not include any specific instructions or ingredients for cooking with eggs and tomatoes. Therefore, I cannot provide a relevant answer based on the recipes available."

### After Fix
- **Query**: "What can I cook with eggs and tomatoes"
- **BM25 Result**: Top-k recipes returned (even with low scores)
- **LLM Response**: Can utilize retrieved context, even if matches are partial, to provide more helpful answers

## Limitations and Recommendations

### Remaining Limitations
1. **Keyword Matching**: BM25 still cannot handle semantic similarity (e.g., "chicken" vs "poultry")
2. **Query Expansion**: Current expansion only handles simple singular/plural, not complex word forms
3. **No Stemming**: Words like "cooking", "cooked", "cooks" are treated as different terms

### Recommendations
1. **Use Hybrid Retrieval**: Combining BM25 with dense embeddings (semantic search) provides the best of both worlds:
   - BM25: Excellent for exact keyword matches
   - Embeddings: Excellent for semantic similarity and variations
   
2. **Advanced Query Processing**: Consider implementing:
   - Stemming or lemmatization (e.g., using NLTK or spaCy)
   - Synonym expansion (e.g., using WordNet)
   - Query rewriting based on common cooking terminology

3. **Evaluation Metrics**: Track retrieval performance separately for:
   - Exact keyword matches
   - Semantic similarity matches
   - Hybrid approach

## Conclusion

The BM25 retrieval issue highlighted the fundamental limitations of keyword-based search for natural language queries. While the implemented fixes improve robustness, the optimal solution for recipe retrieval is a hybrid approach that combines the precision of BM25 with the semantic understanding of dense embeddings. This ensures that queries can be answered regardless of whether they use exact keyword matches or semantic variations.

## Technical Details

- **File Modified**: `src/retrieval/bm25_retriever.py`
- **Key Changes**: 
  - Removed strict score filtering (line 49)
  - Added query expansion method (`_expand_query`)
  - Improved tokenization (`_tokenize`)
- **Impact**: Requires rebuilding BM25 indices for query expansion to take effect
- **Alternative**: Use hybrid retrieval method which works with existing indices

