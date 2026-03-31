"""
Test Gemini API Connection
"""
import os
import sys
from pathlib import Path

# Add app to path
sys.path.insert(0, str(Path(__file__).parent))

# Load .env
try:
    from dotenv import load_dotenv
    env_path = Path(__file__).parent.parent / ".env"
    load_dotenv(env_path)
    print(f"✓ Loaded .env from: {env_path}")
except ImportError:
    print("⚠ python-dotenv not installed")

print("\n" + "=" * 60)
print("Testing Gemini API Connection")
print("=" * 60)

# Check API keys
gemini_key = os.getenv("GEMINI_API_KEY")
google_key = os.getenv("GOOGLE_API_KEY")

print(f"\nAPI Keys Found:")
print(f"  GEMINI_API_KEY: {'✓ Present' if gemini_key else '✗ Not found'}")
if gemini_key:
    print(f"    Value: {gemini_key[:20]}...{gemini_key[-4:]}")

print(f"  GOOGLE_API_KEY: {'✓ Present' if google_key else '✗ Not found'}")
if google_key:
    print(f"    Value: {google_key[:20]}...{google_key[-4:]}")

# Test Gemini service
print(f"\n{'=' * 60}")
print("Testing Gemini Service")
print("=" * 60)

from app.services.gemini_service import gemini_service

success = gemini_service.initialize()

if success:
    print("✓ Gemini initialized successfully!")
    print(f"  Model: {gemini_service.model._model_name if hasattr(gemini_service.model, '_model_name') else 'Unknown'}")
    
    # Test simple query
    print("\nTesting simple query...")
    try:
        response = gemini_service.chat("Hello! Can you explain what a credit score is in one sentence?")
        print(f"\n✓ Response received:")
        print(f"  {response[:200]}{'...' if len(response) > 200 else ''}")
    except Exception as e:
        print(f"✗ Error in chat: {e}")
else:
    print("✗ Gemini initialization failed")
    print("\nPossible issues:")
    print("  1. API key not set or invalid")
    print("  2. google-generativeai package not installed")
    print("  3. Internet connection issue")
    print("\nTo fix:")
    print("  - Check .env file has GEMINI_API_KEY or GOOGLE_API_KEY")
    print("  - Install: pip install google-generativeai")
    print("  - Verify API key at: https://aistudio.google.com/app/apikey")

print("\n" + "=" * 60)
