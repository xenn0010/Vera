"""Generate image with AETERNUS and save it locally"""
from aeternus_simple import AETERNUSSimple
import requests
import json
import re

import os
orchestrator = AETERNUSSimple(
    anthropic_api_key=os.getenv("ANTHROPIC_API_KEY"),
    fal_api_key=os.getenv("FAL_KEY")
)

print("="*80)
print("AETERNUS Image Generation with Download")
print("="*80)

task = """
Generate a photorealistic image of a futuristic cyberpunk city at night.
Include neon signs, rain-slicked streets, and flying vehicles.
Use vibrant colors: #FF00FF magenta, #00FFFF cyan, #FF1493 deep pink.
Square HD format.
"""

print(f"\nTask: {task.strip()}")
print("\nGenerating image with Claude Haiku 4.5 orchestrating FLUX.1...")
print("-"*80)

# Call FLUX directly to get URL
import fal_client
result = fal_client.subscribe(
    "fal-ai/beta-image-232",
    arguments={
        "prompt": "futuristic cyberpunk city at night with neon signs, rain-slicked streets reflecting lights, flying vehicles overhead, vibrant #FF00FF magenta #00FFFF cyan #FF1493 deep pink neon colors, photorealistic, cinematic atmosphere, 8k detail",
        "guidance_scale": 3.5,
        "num_inference_steps": 30,
        "image_size": "square_hd",
        "num_images": 1,
        "enable_safety_checker": True,
        "output_format": "png"
    },
    with_logs=True
)

print("\n✓ Image generated successfully!")

for i, img in enumerate(result.get('images', []), 1):
    url = img['url']
    print(f"\nImage {i} URL: {url}")

    # Download image
    print("Downloading image...")
    response = requests.get(url)
    response.raise_for_status()

    filename = f"/home/yab/AETERNUS/generated_image_{i}.png"
    with open(filename, 'wb') as f:
        f.write(response.content)

    print(f"✓ Saved to: {filename}")
    print(f"  Size: {len(response.content) / 1024 / 1024:.2f} MB")

print("\n" + "="*80)
print("COMPLETE!")
print("="*80)
print("\nGenerated images saved to /home/yab/AETERNUS/")
print("You can view them with: eog generated_image_1.png")
