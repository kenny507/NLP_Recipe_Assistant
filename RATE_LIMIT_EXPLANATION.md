# How OpenAI Rate Limits Work

## Rate Limits Are Rolling Windows (Not Fixed Times)

**Rate limits reset continuously** - they're not tied to a specific time of day. Here's how they work:

### Rolling Window System

OpenAI uses **rolling time windows**:

- **Example:** 3,000 requests per minute
- This means: "You can make 3,000 requests in **any** 60-second window"
- Not: "You can make 3,000 requests per calendar minute"

### How It Works

```
Time:     0s    10s   20s   30s   40s   50s   60s   70s
Window 1: [========================]
Window 2:       [========================]
Window 3:             [========================]
```

Each second, your "window" is the last 60 seconds. If you made 3,000 requests in that window, you're rate limited. As time passes and older requests "age out" of the window, new requests become allowed.

## Types of Limits

OpenAI has multiple rate limits:

1. **Requests per minute (RPM):**
   - Tier 1: 3,000 requests/minute
   - Tier 2: 10,000 requests/minute (higher tiers)

2. **Tokens per minute (TPM):**
   - Varies by model and tier
   - Embeddings: Different limits than chat models

3. **Daily/monthly quotas:**
   - This is separate from rate limits
   - Your billing/budget limits

## Rate Limit Reset Behavior

### Immediate Reset (Rolling Window)
- Limits reset continuously as old requests "age out"
- If you hit a limit at 2:00 PM, you might be able to make requests again at 2:01 PM
- Or even sooner if you slow down

### What Happens When You Hit a Limit

1. **Immediate:** You get a 429 error
2. **Short wait (1-5 minutes):** Usually resets quickly
3. **Longer wait (5-60 minutes):** If you hit multiple limits or have a lower tier

## Practical Example

**Scenario:** You're making requests too fast

```
2:00:00 PM - Request 1
2:00:05 PM - Request 2
2:00:10 PM - Request 3
...
2:00:55 PM - Request 3000 ✅
2:01:00 PM - Request 3001 ❌ RATE LIMITED (3000 in last 60 seconds)

2:01:05 PM - Request 3001 ✅ (Request 1 aged out, only 2999 in window now)
```

The limit resets as requests "fall out" of the 60-second window!

## Why Long Waits Help

When you wait 2-10 minutes:
- Old requests completely "age out" of all windows
- Your rate limit count resets to zero
- Fresh start for making new requests

## Current Settings & Limits

With our current conservative settings:
- **Batch size:** 500 chunks
- **Delay:** 1.0 second between batches
- **Speed:** ~60 requests/minute
- **OpenAI limit:** 3,000 requests/minute (we're way under!)

We're making requests at **2% of the limit**, so rate limits shouldn't happen with these settings.

## Checking Your Limits

To see your actual limits:
1. Go to: https://platform.openai.com/account/limits
2. Look for "Rate limits" section
3. Check your tier and limits

## Summary

- ✅ **Rate limits reset continuously** (rolling windows)
- ✅ **No fixed reset time** (like midnight)
- ✅ **Wait 2-10 minutes** = old requests age out
- ✅ **Current settings are very conservative** (60 req/min vs 3000 limit)

The longer you wait, the more requests "age out" of the window, allowing you to proceed!

