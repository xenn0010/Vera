"""Quick test with hardcoded API keys"""
from aeternus_simple import AETERNUSSimple

import os
orchestrator = AETERNUSSimple(
    anthropic_api_key=os.getenv("ANTHROPIC_API_KEY"),
    fal_api_key=os.getenv("FAL_KEY")
)

print("Testing simple image generation...")
result = orchestrator.execute("""
Generate a photorealistic image of a red sports car.
Use square HD format.
""")

print("\nResult:")
print(result)
