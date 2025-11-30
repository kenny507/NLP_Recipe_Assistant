# Do Token Limits Reset?

Yes, but it depends on the type of limit!

## Types of Limits

### 1. **Per-Minute Limits** (Rolling Window) ✅ Reset Continuously
- **TPM (Tokens Per Minute):** 200,000
- **RPM (Requests Per Minute):** 500

**How they work:**
- ✅ **Rolling 60-second window** (like rate limits)
- ✅ Reset **continuously** as old requests "age out"
- ✅ Not tied to a specific time

**Example:**
```
2:00:00 PM - Sent 200,000 tokens
2:01:00 PM - Can send more (old tokens aged out)
```

---

### 2. **Daily Limits** (Fixed Reset Time) ⏰ Reset at Specific Time
- **TPD (Tokens Per Day):** 2,000,000
- **RPD (Requests Per Day):** 10,000

**How they work:**
- ⏰ Reset at a **fixed time** (usually midnight UTC or your billing cycle)
- ⏰ Count resets to 0 at the reset time
- ⏰ You need to wait until the reset time

**Reset time:**
- Usually **midnight UTC** (check your OpenAI dashboard)
- Or based on your billing cycle start date

---

## Your Problem: 1000% Over Token Limit

You're sending **~2,000,000 tokens/minute** but your limit is **200,000 TPM**.

This means you're **10x over** the limit!

## Solutions

### Option 1: Reduce Batch Size Dramatically
- Current: 250 chunks/batch
- Need: ~10-20 chunks/batch (to stay under 200k TPM)

### Option 2: Increase Delay Dramatically
- Current: 2.0 seconds
- Need: ~10-20 seconds between batches

### Option 3: Combination (Recommended)
- Batch size: 20 chunks
- Delay: 10 seconds
- This gives you: ~6 requests/min × 20 chunks × 300 tokens = ~36,000 TPM (safe!)

---

## Quick Fix

Based on your limits (200k TPM, 500 RPM), here's what will work:

```python
batch_size = 50  # Much smaller batches
delay = 5.0      # 5 seconds between batches
```

This gives you:
- 12 requests/minute
- 50 chunks × 300 tokens = 15,000 tokens per request
- 12 × 15,000 = 180,000 TPM ✅ (under 200k limit!)

---

## Summary

- ✅ **TPM/RPM limits:** Reset continuously (rolling window)
- ⏰ **TPD/RPD limits:** Reset at fixed time (daily)
- ❌ **Your issue:** Token per minute limit (too many tokens at once)
- ✅ **Solution:** Dramatically reduce batch size or increase delay

