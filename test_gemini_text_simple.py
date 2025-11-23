"""
Simple test to verify Gemini integration works with text prompts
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
print("AETERNUS Integration Test - Text Only")
print("=" * 80)
print()

task = "Generate a photorealistic image of a red Ferrari 488 with exact color #FF2800"

print(f"Task: {task}")
print()
print("Executing with Claude orchestrator...")
print("-" * 80)

result = orchestrator.execute(task)

print()
print("=" * 80)
print("RESULT")
print("=" * 80)
print(result)
