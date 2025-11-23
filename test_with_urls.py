"""Test that shows actual image URLs"""
from aeternus_simple import AETERNUSSimple
import json

import os
orchestrator = AETERNUSSimple(
    anthropic_api_key=os.getenv("ANTHROPIC_API_KEY"),
    fal_api_key=os.getenv("FAL_KEY")
)

print("="*80)
print("Testing FLUX.1 Image Generation with URL Output")
print("="*80)

# Modify the flux function to show URLs
import fal_client

task = "Generate a red Ferrari sports car, photorealistic, studio lighting"

print(f"\nTask: {task}")
print("\nCalling FLUX.1 directly to get image URLs...")

result = fal_client.subscribe(
    "fal-ai/beta-image-232",
    arguments={
        "prompt": "red Ferrari sports car parked in modern showroom, photorealistic, professional studio lighting, glossy paint, dramatic shadows, 8k detail, centered composition",
        "guidance_scale": 3.5,
        "num_inference_steps": 30,
        "image_size": "square_hd",
        "num_images": 1,
        "enable_safety_checker": True,
        "output_format": "png"
    },
    with_logs=True
)

print("\n" + "="*80)
print("RESULT")
print("="*80)
print(f"\nGenerated Images:")
for i, img in enumerate(result.get('images', []), 1):
    print(f"\nImage {i}:")
    print(f"  URL: {img['url']}")
    print(f"  Type: {img.get('content_type', 'N/A')}")
    print(f"  Size: {img.get('file_size', 0) / 1024 / 1024:.2f} MB")

print(f"\nPrompt used: {result.get('prompt', 'N/A')}")
print(f"Seed: {result.get('seed', 'N/A')}")

print("\n" + "="*80)
print("To view the image, copy the URL above and open it in your browser")
print("="*80)
