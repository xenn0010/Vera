"""
Test Gemini video analysis with file upload
"""
import os
import subprocess
from dotenv import load_dotenv
from google import genai

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

print("=" * 80)
print("Gemini Video Analysis with File Upload Test")
print("=" * 80)
print()

# Download a sample video
video_path = "/tmp/test_video.mp4"
video_url = "https://sample-videos.com/video321/mp4/240/big_buck_bunny_240p_1mb.mp4"

print(f"Downloading sample video...")
subprocess.run(["curl", "-L", "-o", video_path, video_url], capture_output=True)

if os.path.exists(video_path):
    print(f"Downloaded: {video_path} ({os.path.getsize(video_path)} bytes)")
    print()

    try:
        client = genai.Client(api_key=api_key)

        print("Uploading video to Gemini...")
        uploaded_file = client.files.upload(file=video_path)
        print(f"Uploaded: {uploaded_file.name}")
        print()

        print("Analyzing video...")
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=["Describe this video in detail. What happens in it?", uploaded_file]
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

else:
    print("Failed to download video")
