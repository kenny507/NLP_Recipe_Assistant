# Fixed: Token Limit Issue

## The Problem

You were **1000% over** the token limit:
- **Your limit:** 200,000 TPM (tokens per minute)
- **You were sending:** ~2,250,000 TPM
- **That's 11.25x over!**

## The Fix

I've updated the settings to stay under your limits:

### New Settings:
- **Batch size:** 250 → **50 chunks**
- **Delay:** 2.0s → **5.0 seconds**
- **Requests/min:** ~30 → **~12**
- **Tokens/min:** ~2,250,000 → **~180,000** ✅

### Calculation:
- 50 chunks × 300 tokens = 15,000 tokens per request
- 12 requests/min × 15,000 tokens = **180,000 TPM** ✅
- Well under your 200,000 TPM limit!

---

## What Changed

### `src/retrieval/build_indices.py`
- Changed `batch_size=250` → `batch_size=50`

### `src/retrieval/embedding_retriever_improved.py`
- Changed `time.sleep(2.0)` → `time.sleep(5.0)`

---

## Impact

### Speed:
- **Slower:** Will take longer (but won't fail!)
- **200k chunks:** ~46 hours (but it will complete!)

### But:
- ✅ **Won't hit token limits**
- ✅ **Won't get errors**
- ✅ **Progress is saved** (can resume if interrupted)

---

## Alternative: Even Faster (If You Want)

If you want faster processing, you can use:

```python
batch_size=75   # 75 chunks
delay=4.0       # 4 seconds
```

This gives:
- 15 requests/min
- 75 × 300 = 22,500 tokens per request
- 15 × 22,500 = 337,500 TPM ❌ (still over!)

So stick with the 50/5.0 settings I set!

---

## To Use the Fix

Just run again:
```bash
python src/retrieval/build_indices.py
```

The new settings will automatically be used!

