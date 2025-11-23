"""
Direct test of Gemini video analysis with a sample video
"""
import os
from dotenv import load_dotenv
from google import genai
from google.genai.types import Part

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

print("=" * 80)
print("Gemini Video Analysis Direct Test")
print("=" * 80)
print()

try:
    client = genai.Client(api_key=api_key)

    # Using a sample video from Wikipedia Commons
    video_url = "https://upload.wikimedia.org/wikipedia/commons/transcoded/d/dd/Gfp-wisconsin-madison-the-nature-boardwalk.webm/Gfp-wisconsin-madison-the-nature-boardwalk.webm.480p.vp9.webm"

    print(f"Analyzing video: {video_url}")
    print("Sending request to Gemini...")
    print()

    video_part = Part.from_uri(
        file_uri=video_url,
        mime_type="video/webm"
    )

    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=["Describe this video in detail. What do you see?", video_part]
    )

    print("SUCCESS")
    print("-" * 80)
    print(f"Analysis:\n{response.text}")
    print("=" * 80)

except Exception as e:
    print("FAILED")
    print("-" * 80)
    print(f"Error: {e}")
    print("=" * 80)
