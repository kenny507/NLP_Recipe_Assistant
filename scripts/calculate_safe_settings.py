"""
Calculate safe batch size and delay to stay under token limits.
"""

def calculate_safe_settings():
    """Calculate safe settings based on limits."""
    
    print("=" * 60)
    print("TOKEN LIMIT CALCULATION")
    print("=" * 60)
    
    # Your limits
    TPM_LIMIT = 200_000  # Tokens per minute
    RPM_LIMIT = 500      # Requests per minute
    
    # Estimate tokens per chunk (recipe chunks are ~300 tokens on average)
    TOKENS_PER_CHUNK = 300
    
    print(f"\n📊 Your Limits:")
    print(f"   Tokens per minute (TPM): {TPM_LIMIT:,}")
    print(f"   Requests per minute (RPM): {RPM_LIMIT:,}")
    
    print(f"\n📏 Assumptions:")
    print(f"   Average tokens per chunk: ~{TOKENS_PER_CHUNK}")
    
    # Calculate safe options
    print(f"\n💡 Safe Settings Options:")
    print(f"\n{'Option':<10} {'Delay':<10} {'RPM':<10} {'Batch Size':<15} {'TPM':<15} {'Status'}")
    print("-" * 70)
    
    options = [
        (2.0, "2.0s"),
        (5.0, "5.0s"),
        (10.0, "10.0s"),
        (15.0, "15.0s"),
        (20.0, "20.0s"),
    ]
    
    for delay, delay_str in options:
        rpm = 60 / delay
        max_tokens_per_request = TPM_LIMIT / rpm
        max_batch_size = int(max_tokens_per_request / TOKENS_PER_CHUNK)
        
        # Make sure we don't exceed RPM limit
        if rpm > RPM_LIMIT:
            status = "❌ Over RPM limit"
        elif max_batch_size < 1:
            status = "❌ Batch too small"
        else:
            actual_tpm = rpm * max_batch_size * TOKENS_PER_CHUNK
            if actual_tpm <= TPM_LIMIT * 0.95:  # 95% to be safe
                status = "✅ SAFE"
            else:
                status = "⚠️  Close to limit"
        
        print(f"{delay_str:<10} {delay:<10.1f} {rpm:<10.1f} {max_batch_size:<15} {rpm * max_batch_size * TOKENS_PER_CHUNK:>12,.0f} {status}")
    
    # Recommended settings
    print(f"\n🎯 Recommended Settings:")
    print(f"   For safety (90% of limit):")
    safe_tpm = TPM_LIMIT * 0.90
    recommended_delay = 10.0
    recommended_rpm = 60 / recommended_delay
    recommended_batch_size = int((safe_tpm / recommended_rpm) / TOKENS_PER_CHUNK)
    
    print(f"   - Delay: {recommended_delay} seconds")
    print(f"   - Batch size: {recommended_batch_size} chunks")
    print(f"   - Requests/min: {recommended_rpm:.1f}")
    print(f"   - Tokens/min: ~{recommended_rpm * recommended_batch_size * TOKENS_PER_CHUNK:,.0f}")
    print(f"   - Utilization: {(recommended_rpm * recommended_batch_size * TOKENS_PER_CHUNK) / TPM_LIMIT * 100:.1f}% of limit")
    
    print(f"\n   This will be slow but SAFE!")
    print(f"   Time for 200k chunks: ~{(200_000 / recommended_batch_size * recommended_delay / 60):.1f} hours")

if __name__ == "__main__":
    calculate_safe_settings()

