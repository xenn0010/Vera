"""
Test Gemini video analysis integration with AETERNUS
"""
import os
from dotenv import load_dotenv
from aeternus_simple import AETERNUSSimple

load_dotenv()

orchestrator = AETERNUSSimple(
    anthropic_api_key=os.getenv("ANTHROPIC_API_KEY"),
    fal_api_key=os.getenv("FAL_KEY"),
    gemini_api_key=os.getenv("GEMINI_API_KEY")
)

print("=" * 80)
print("AETERNUS Gemini Video Analysis Test")
print("=" * 80)
print()

test_video_url = "https://www.youtube.com/watch?v=3KtWfp0UopM"

task = f"""Analyze this video and provide a detailed description:
{test_video_url}

Include:
- What objects and people appear
- What actions are happening
- The overall scene and setting
- Any notable details"""

print(f"Task: Analyze YouTube video")
print(f"URL: {test_video_url}")
print()
print("Executing with Claude orchestrator...")
print("-" * 80)

result = orchestrator.execute(task)

print()
print("=" * 80)
print("RESULT")
print("=" * 80)
print(result)
