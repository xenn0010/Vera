"""
List available Gemini models
"""
import os
from dotenv import load_dotenv
from google import genai

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

print("=" * 80)
print("Available Gemini Models")
print("=" * 80)

try:
    client = genai.Client(api_key=api_key)

    models = client.models.list()

    for model in models:
        print(f"\nModel: {model.name}")
        if hasattr(model, 'display_name'):
            print(f"  Display name: {model.display_name}")
        print(f"  Attributes: {dir(model)}")

except Exception as e:
    print(f"Error: {e}")
