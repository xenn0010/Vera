"""
Test complete AETERNUS workflow with local video
Replace object in video with physics-aware generation
"""
import os
from dotenv import load_dotenv
from aeternus_simple import AETERNUSSimple

load_dotenv()

# Initialize orchestrator
orchestrator = AETERNUSSimple(
    anthropic_api_key=os.getenv("ANTHROPIC_API_KEY"),
    fal_api_key=os.getenv("FAL_KEY"),
    gemini_api_key=os.getenv("GEMINI_API_KEY"),
    sam3_api_url=os.getenv("SAM3_API_URL")
)

print("=" * 80)
print("AETERNUS Complete Workflow Test")
print("=" * 80)
print(f"Video: /home/yab/Downloads/ytvideo.mp4")
print(f"SAM3 API: {orchestrator.sam3_api_url}")
print()

# Task: Replace object in video
task = """
Analyze the video at /home/yab/Downloads/ytvideo.mp4.

First, identify what objects are in the video using SAM3.
Then, analyze the lighting and physics of the scene using Gemini.
Finally, tell me what you found and what you could replace.
"""

print("Executing workflow...")
print("-" * 80)

result = orchestrator.execute(task)

print()
print("=" * 80)
print("RESULT")
print("=" * 80)
print(result)
print()
