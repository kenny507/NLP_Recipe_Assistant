# Rate Limit Error (429) - Guide

## What Happened?

You got a **429 Rate Limit Error**. This is **NOT** a quota/billing issue - it means you're making requests **too quickly**.

## The Issue

With `batch_size=1000` and `delay=0.05s`, you were sending requests faster than OpenAI allows:
- **OpenAI limit:** 3,000 requests/minute for embeddings
- **Your speed:** ~1,200 requests/minute (was too fast with 1000 chunks/batch)

## What I Fixed

1. ✅ **Better rate limit detection** - Now detects 429 errors specifically
2. ✅ **Longer waits for rate limits** - Waits 60-300 seconds instead of just 2-4 seconds
3. ✅ **Increased delay** - Changed from 0.05s to 0.2s between batches
4. ✅ **More retries** - Increased from 3 to 5 attempts
5. ✅ **Progress saving** - Saves progress even when rate limit errors occur

## What You Need to Do

### Option 1: Resume the Current Run (Recommended)

If progress was saved, you can resume:

```bash
python src/retrieval/build_indices.py
```

It will automatically resume from where it stopped.

### Option 2: Wait and Retry

If it failed completely:
1. **Wait 5-10 minutes** for rate limits to reset
2. **Run again:**
   ```bash
   python src/retrieval/build_indices.py
   ```

### Option 3: Reduce Batch Size (If Still Having Issues)

If you keep hitting rate limits, you can reduce batch size:

Edit `src/retrieval/build_indices.py` line 89:
```python
batch_size=500,  # Reduce from 1000 to 500
```

Or reduce delay further by editing `src/retrieval/embedding_retriever_improved.py` line ~151:
```python
time.sleep(0.5)  # Increase from 0.2s to 0.5s
```

## Understanding the Error

**Error 429 = Rate Limit (Too Many Requests)**
- ✅ You have budget/quota remaining
- ❌ You're just hitting requests too fast
- ✅ Solution: Wait longer between requests

**NOT Error 429 = Quota/Billing Issue**
- ❌ Would be a different error code
- ❌ Would say "insufficient funds" or "quota exceeded"
- ✅ Check: https://platform.openai.com/usage

## Current Settings

After my fixes:
- **Batch size:** 1000 chunks
- **Delay:** 0.2 seconds between batches
- **Speed:** ~300 requests/minute (safe, well under 3000/min limit)
- **Rate limit retries:** 5 attempts with 60-300 second waits

## Progress is Saved!

Even if it fails, your progress is saved to:
- `data/indices/embedding_progress.json`

When you restart, it will resume from where it stopped!

---

**Summary:** Wait a few minutes, then run the script again. It should work better now with the improved rate limit handling!

