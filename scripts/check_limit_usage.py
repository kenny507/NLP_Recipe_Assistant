"""
Check if you're hitting OpenAI API limits based on your chunk size and batch settings.
"""

def calculate_token_usage():
    """Estimate token usage for embeddings."""
    
    print("=" * 60)
    print("OPENAI LIMIT ANALYSIS")
    print("=" * 60)
    
    # Your limits (from what you showed)
    limits = {
        'TPM': 200_000,  # Tokens per minute
        'RPM': 500,      # Requests per minute
        'RPD': 10_000,   # Requests per day
        'TPD': 2_000_000 # Tokens per day
    }
    
    print("\n📊 Your Account Limits:")
    print(f"   Tokens per minute (TPM): {limits['TPM']:,}")
    print(f"   Requests per minute (RPM): {limits['RPM']:,}")
    print(f"   Requests per day (RPD): {limits['RPD']:,}")
    print(f"   Tokens per day (TPD): {limits['TPD']:,}")
    
    # Current settings
    batch_size = 250  # From build_indices.py
    delay = 2.0  # seconds between batches
    requests_per_minute = 60 / delay  # ~30 requests/min
    
    print("\n⚙️  Current Settings:")
    print(f"   Batch size: {batch_size} chunks per request")
    print(f"   Delay: {delay} seconds between requests")
    print(f"   Requests per minute: ~{requests_per_minute:.1f}")
    
    # Estimate tokens per chunk
    # Recipe chunks are typically 100-500 tokens each
    # Let's use 300 tokens per chunk as average
    avg_tokens_per_chunk = 300
    
    tokens_per_request = batch_size * avg_tokens_per_chunk
    tokens_per_minute = requests_per_minute * tokens_per_request
    
    print("\n📈 Estimated Usage:")
    print(f"   Average tokens per chunk: ~{avg_tokens_per_chunk}")
    print(f"   Tokens per request: ~{tokens_per_request:,} ({batch_size} chunks × {avg_tokens_per_chunk} tokens)")
    print(f"   Tokens per minute: ~{tokens_per_minute:,.0f}")
    
    # Check limits
    print("\n🔍 Limit Analysis:")
    
    # RPM check
    if requests_per_minute <= limits['RPM']:
        usage_pct = (requests_per_minute / limits['RPM']) * 100
        print(f"   ✅ Requests/min: {requests_per_minute:.1f} / {limits['RPM']:,} ({usage_pct:.1f}%) - SAFE")
    else:
        usage_pct = (requests_per_minute / limits['RPM']) * 100
        print(f"   ❌ Requests/min: {requests_per_minute:.1f} / {limits['RPM']:,} ({usage_pct:.1f}%) - OVER LIMIT!")
    
    # TPM check
    if tokens_per_minute <= limits['TPM']:
        usage_pct = (tokens_per_minute / limits['TPM']) * 100
        print(f"   ✅ Tokens/min: ~{tokens_per_minute:,.0f} / {limits['TPM']:,} ({usage_pct:.1f}%) - SAFE")
    else:
        usage_pct = (tokens_per_minute / limits['TPM']) * 100
        print(f"   ❌ Tokens/min: ~{tokens_per_minute:,.0f} / {limits['TPM']:,} ({usage_pct:.1f}%) - OVER LIMIT!")
        print(f"\n   ⚠️  THIS IS LIKELY YOUR PROBLEM!")
        print(f"      You're sending too many tokens per minute.")
    
    # Recommendations
    print("\n💡 Recommendations:")
    
    if tokens_per_minute > limits['TPM']:
        # Calculate safe batch size
        safe_tokens_per_request = limits['TPM'] / requests_per_minute
        safe_batch_size = int(safe_tokens_per_request / avg_tokens_per_chunk)
        
        print(f"   ❌ You're OVER the token limit!")
        print(f"\n   📉 To stay under {limits['TPM']:,} TPM:")
        print(f"      - Reduce batch size to ~{safe_batch_size} chunks")
        print(f"      - OR increase delay to ~{60 / (limits['TPM'] / tokens_per_request):.1f} seconds")
        print(f"      - OR both: batch_size={max(50, safe_batch_size//2)}, delay={delay*2:.1f}s")
    
    if requests_per_minute > limits['RPM']:
        safe_delay = 60 / limits['RPM']
        print(f"   ❌ You're OVER the request limit!")
        print(f"      - Increase delay to ~{safe_delay:.1f} seconds")
    
    # Day limits
    requests_per_day_estimate = requests_per_minute * 60 * 24
    tokens_per_day_estimate = tokens_per_minute * 60 * 24
    
    print(f"\n📅 Estimated Daily Usage (if running continuously):")
    print(f"   Requests: ~{requests_per_day_estimate:,.0f} / {limits['RPD']:,} ({requests_per_day_estimate/limits['RPD']*100:.1f}%)")
    print(f"   Tokens: ~{tokens_per_day_estimate:,.0f} / {limits['TPD']:,} ({tokens_per_day_estimate/limits['TPD']*100:.1f}%)")
    
    if tokens_per_day_estimate > limits['TPD']:
        print(f"\n   ⚠️  Daily token limit would be exceeded if running all day!")
    
    print("\n" + "=" * 60)

if __name__ == "__main__":
    calculate_token_usage()

