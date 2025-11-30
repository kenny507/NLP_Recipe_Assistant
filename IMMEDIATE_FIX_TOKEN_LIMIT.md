# Immediate Fix: Token Limit Exceeded

## Current Situation

- **Your limit:** 200,000 TPM
- **You're sending:** 2,000,000 TPM (10x over!)
- **Result:** Can't make any requests until limit clears

## Immediate Steps

### Step 1: STOP and WAIT ⏸️

1. **Stop the script** if it's still running (Ctrl+C)
2. **Wait 2-3 minutes** for the rolling window to clear
   - The rolling window resets as old requests "age out"
   - After 1-2 minutes, you should be able to make requests again

### Step 2: Use Ultra-Conservative Settings

I've already updated the code, but let's make it even safer:

**Current (after my fix):**
- Batch size: 50 chunks
- Delay: 5.0 seconds
- ~180,000 TPM (safe, but close)

**Even safer option:**
- Batch size: 30 chunks
- Delay: 10.0 seconds
- ~54,000 TPM (very safe!)

### Step 3: Resume Building Indices

After waiting 2-3 minutes:
```bash
python src/retrieval/build_indices.py
```

It will use the new conservative settings automatically.

---

## Settings Already Applied

✅ Batch size: 50 chunks (reduced from 250)  
✅ Delay: 5.0 seconds (increased from 2.0)

These settings give you:
- 12 requests/minute
- 15,000 tokens per request (50 × 300)
- 180,000 TPM total (under 200k limit ✅)

---

## If You Want Even More Safety

You can edit `src/retrieval/build_indices.py` line 89:

```python
batch_size=30,  # Even smaller for more safety
```

And `src/retrieval/embedding_retriever_improved.py` line 166:

```python
time.sleep(10.0)  # 10 seconds for maximum safety
```

This gives:
- 6 requests/minute
- 30 × 300 = 9,000 tokens per request
- 6 × 9,000 = 54,000 TPM (very safe, but slower)

---

## Summary

1. ⏸️ **Stop the script** (if running)
2. ⏳ **Wait 2-3 minutes** for rolling window to clear
3. ✅ **Settings already fixed** - just run again
4. 🚀 **Resume:** `python src/retrieval/build_indices.py`

The code will automatically use safe settings and stay under your limits!

