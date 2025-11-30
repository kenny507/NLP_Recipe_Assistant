# Billing Issue: Negative Credit Balance

## The Problem

**Your credit balance: -$0.18** ❌

This means:
- ❌ You've **exceeded your available credits**
- ❌ OpenAI is **blocking all API requests** until you add funds
- ❌ This is **NOT a rate limit** - it's a billing/quota issue
- ❌ Even with conservative settings, requests won't work until balance is positive

---

## The Solution

### You Need to Add Credits/Payment

1. **Go to billing:** https://platform.openai.com/account/billing
2. **Add payment method** (if not already set)
3. **Add credits** or set up automatic payments
4. **Make sure balance is positive** (at least a few dollars)

---

## Steps to Fix

### Step 1: Check Your Billing
1. Visit: https://platform.openai.com/account/billing
2. See your current balance and usage

### Step 2: Add Payment Method
1. If no payment method:
   - Add a credit card or other payment method
   - This enables automatic payments

### Step 3: Add Credits (if needed)
1. Option A: Set up automatic billing
   - Charges your card automatically when balance is low
2. Option B: Add credits manually
   - Add a specific amount to your account

### Step 4: Verify Balance is Positive
- Your balance should show a positive amount (e.g., $5.00, $10.00)
- Even $1.00 should be enough to continue

---

## After Adding Credits

Once your balance is positive:

1. **Wait 1-2 minutes** for the account to update
2. **Run the script again:**
   ```bash
   python src/retrieval/build_indices.py
   ```
3. **It will use the conservative settings** I've already configured:
   - Batch size: 30 chunks
   - Delay: 10 seconds
   - ~54,000 TPM (well under limits)

---

## Cost Estimate

For **200,000 chunks:**
- Cost: ~$20-30 (depending on chunk size)
- Make sure you have at least $50 in credits to be safe
- Progress saves automatically, so you can add credits anytime

---

## Why This Happened

The error message was misleading:
- Said "quota exceeded" 
- Actually meant "negative credit balance"
- Not a rate limit - it's a billing issue

---

## Summary

1. ❌ **Problem:** Negative credit balance (-$0.18)
2. ✅ **Solution:** Add credits/payment method to OpenAI account
3. ✅ **Then:** Wait 1-2 minutes and restart script
4. ✅ **Settings:** Already configured to be safe

**Once your balance is positive, everything will work!**

