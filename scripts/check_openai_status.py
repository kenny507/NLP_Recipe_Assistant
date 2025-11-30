"""
Check OpenAI account status and limits.
Helps diagnose if issues are quota/billing vs rate limits.
"""

import os
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

def check_openai_status():
    """Check OpenAI account status."""
    api_key = os.getenv("OPENAI_API_KEY")
    
    if not api_key:
        print("❌ OPENAI_API_KEY not found in environment!")
        return
    
    print("=" * 60)
    print("OPENAI ACCOUNT STATUS CHECK")
    print("=" * 60)
    
    client = OpenAI(api_key=api_key)
    
    # Try a simple test request
    print("\n📡 Testing API connection...")
    try:
        # Try to get a single embedding to test
        response = client.embeddings.create(
            model="text-embedding-ada-002",
            input="test"
        )
        print("✅ API connection successful!")
        print(f"   Embedding dimension: {len(response.data[0].embedding)}")
        
    except Exception as e:
        error_str = str(e)
        print(f"❌ API Error: {e}")
        
        if '429' in error_str:
            print("\n🔍 Analysis: This is a RATE LIMIT (429)")
            print("   - Too many requests too fast")
            print("   - Usually resets in a few minutes")
            print("   - Solution: Wait longer or slow down requests")
            
        elif 'quota' in error_str.lower() or 'insufficient' in error_str.lower():
            print("\n🔍 Analysis: This might be a QUOTA/BILLING issue")
            print("   - Possible causes:")
            print("     1. Spending limit reached")
            print("     2. Payment method issue")
            print("     3. Account tier limits")
            print("     4. Actual quota/budget exhausted")
            print("\n   💡 Check your account:")
            print("     - https://platform.openai.com/account/billing")
            print("     - https://platform.openai.com/account/limits")
            print("     - https://platform.openai.com/usage")
        else:
            print(f"\n🔍 Unknown error type: {error_str}")
    
    print("\n" + "=" * 60)
    print("MANUAL CHECKS NEEDED")
    print("=" * 60)
    print("\nPlease check these in your browser:")
    print("\n1. Billing & Usage:")
    print("   https://platform.openai.com/account/billing")
    print("   - Check remaining credits/budget")
    print("   - Verify payment method is valid")
    print("   - Check spending limits")
    
    print("\n2. Rate Limits:")
    print("   https://platform.openai.com/account/limits")
    print("   - Check your tier and limits")
    print("   - Requests per minute (RPM)")
    print("   - Tokens per minute (TPM)")
    
    print("\n3. Usage:")
    print("   https://platform.openai.com/usage")
    print("   - Check your actual API usage")
    print("   - See if you're hitting limits")

if __name__ == "__main__":
    check_openai_status()

