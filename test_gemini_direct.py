"""
Direct test of Gemini API to verify credentials and basic functionality
"""
import os
from dotenv import load_dotenv
from google import genai

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

print("=" * 80)
print("Gemini API Direct Test")
print("=" * 80)
print(f"API Key: {api_key[:20]}..." if api_key else "No API key found")
print()

try:
    client = genai.Client(api_key=api_key)

    print("Testing basic text generation...")
    response = client.models.generate_content(
        model="gemini-2.0-flash-exp",
        contents="Describe what a red Ferrari looks like in one sentence."
    )

    print("SUCCESS")
    print("-" * 80)
    print(f"Response: {response.text}")
    print("=" * 80)
    print("Gemini API is working correctly")

except Exception as e:
    print("FAILED")
    print("-" * 80)
    print(f"Error: {e}")
    print("=" * 80)
