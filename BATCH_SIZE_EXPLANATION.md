# Batch Size Comparison: 100 vs 1000

## Quick Answer

**Batch size = 100:**
- ✅ Safer (less likely to hit rate limits)
- ✅ More reliable (fewer timeouts/errors)
- ❌ Slower (more API calls)
- ❌ More overhead

**Batch size = 1000:**
- ✅ Faster (10x fewer API calls)
- ✅ More efficient
- ❌ Higher risk of rate limits
- ❌ More likely to fail if one batch errors

---

## Detailed Comparison

### What is Batch Size?

Batch size determines how many chunks are sent to OpenAI in a **single API call** for embedding generation.

- **Batch 100:** Send 100 chunks → get 100 embeddings → repeat
- **Batch 1000:** Send 1000 chunks → get 1000 embeddings → repeat

### Current Settings

Looking at your code:
- **Default:** `batch_size = 100` (line 27 in `embedding_retriever_improved.py`)
- **OpenAI limit:** Up to 2048 chunks per request
- **Current delay:** 0.1 seconds between batches (line 129)

---

## Performance Comparison

For **200,000 chunks:**

### Batch Size = 100
- **API calls:** 2,000 calls (200k ÷ 100)
- **Time estimate:** 
  - API time: ~2,000 calls × 0.5s = ~17 minutes
  - Delay time: ~2,000 × 0.1s = ~3 minutes
  - **Total: ~20-25 minutes**
- **Rate limit risk:** Very low

### Batch Size = 1000
- **API calls:** 200 calls (200k ÷ 1000)
- **Time estimate:**
  - API time: ~200 calls × 2s = ~7 minutes
  - Delay time: ~200 × 0.1s = ~20 seconds
  - **Total: ~8-10 minutes**
- **Rate limit risk:** Medium

**Time savings: ~50-60% faster with batch size 1000!**

---

## Tradeoffs

### Batch Size = 100 ✅ **Current (Safer)**

**Pros:**
- ✅ Very reliable - unlikely to hit rate limits
- ✅ Easier error recovery (smaller batches to retry)
- ✅ Less memory usage per batch
- ✅ Better for unstable connections

**Cons:**
- ❌ Slower (more API calls = more overhead)
- ❌ More network round-trips
- ❌ Higher total API call count

**Best for:**
- First-time runs
- Unreliable network
- When you want maximum reliability

---

### Batch Size = 1000 ⚡ **Faster (More Efficient)**

**Pros:**
- ✅ **Much faster** (10x fewer API calls)
- ✅ More efficient API usage
- ✅ Lower total overhead
- ✅ Better for large datasets

**Cons:**
- ⚠️ Higher risk of rate limit errors
- ⚠️ Larger batches = more data lost if error occurs
- ⚠️ Might need to adjust delays

**Best for:**
- When you've tested the system works
- Large datasets (200k+ chunks)
- When you want speed
- Stable network connection

---

## Recommended Settings

### For 200k Chunks:

**Option 1: Safe & Reliable (Current)**
```python
batch_size = 100
delay = 0.1 seconds
```
- Time: ~20-25 minutes
- Risk: Very low

**Option 2: Balanced**
```python
batch_size = 500
delay = 0.05 seconds
```
- Time: ~12-15 minutes
- Risk: Low

**Option 3: Fast (Recommended for large datasets)**
```python
batch_size = 1000
delay = 0.05 seconds
```
- Time: ~8-10 minutes
- Risk: Medium (but manageable with retry logic)

---

## How to Change Batch Size

### Method 1: Update `build_indices.py`

Find line ~86 and change:
```python
embedding_retriever = EmbeddingRetrieverImproved(
    chunks,
    embedding_model=config['openai']['embedding_model'],
    batch_size=1000,  # Change from 100 to 1000
    progress_file=str(progress_file)
)
```

### Method 2: Add to `config.yaml`

Add batch size to config:
```yaml
retrieval:
  embedding_batch_size: 1000  # Add this line
```

Then update `build_indices.py` to read from config.

---

## Cost Comparison

**Cost is the same regardless of batch size!**
- OpenAI charges per token, not per API call
- 200k chunks cost the same whether sent in 200 calls or 2,000 calls

---

## Recommendation

For **200k chunks**, I recommend:

**Batch size = 500-1000** with **delay = 0.05s**

This gives you:
- ✅ 2-3x speed improvement
- ✅ Still reliable (has retry logic)
- ✅ Progress saving works the same

The current code has:
- ✅ Retry logic (3 attempts per batch)
- ✅ Progress saving (resumes if interrupted)
- ✅ Error handling

So increasing batch size is **safe** and will make it **faster**!

---

## Example Timeline

**200,000 chunks:**

| Batch Size | API Calls | Estimated Time | Risk Level |
|------------|-----------|----------------|------------|
| 100        | 2,000     | ~20-25 min     | Very Low   |
| 500        | 400       | ~12-15 min     | Low        |
| 1000       | 200       | ~8-10 min      | Medium     |
| 2048       | 98        | ~5-7 min       | Higher     |

**Recommendation:** Start with **1000** for a good balance!

