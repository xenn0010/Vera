"""
Test NVIDIA Nemotron via NVIDIA API Cloud (build.nvidia.com)
Using the API key from nemotron.md
"""
import requests
import json

print("="*80)
print("NVIDIA Nemotron Cloud API Test")
print("="*80)

# API key from nemotron.md
api_key = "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"

# Test image
test_image_url = "https://upload.wikimedia.org/wikipedia/commons/thumb/d/dd/Gfp-wisconsin-madison-the-nature-boardwalk.jpg/2560px-Gfp-wisconsin-madison-the-nature-boardwalk.jpg"

print(f"\nAPI Key: {api_key[:20]}...")
print(f"Test Image: {test_image_url[:60]}...")
print("\nSending request to NVIDIA API Cloud...")

# NVIDIA NIM API endpoint
url = "https://ai.api.nvidia.com/v1/vlm/nvidia/nemotron-nano-12b-v2-vl"

headers = {
    "Authorization": f"Bearer {api_key}",
    "Accept": "application/json"
}

payload = {
    "messages": [
        {
            "role": "user",
            "content": f'Describe this image in detail. What do you see? <img src="{test_image_url}" />'
        }
    ],
    "max_tokens": 1024,
    "temperature": 0.2,
    "top_p": 0.7,
    "stream": False
}

try:
    response = requests.post(url, headers=headers, json=payload, timeout=30)

    print(f"\nHTTP Status: {response.status_code}")

    if response.status_code == 200:
        result = response.json()

        print("\n" + "="*80)
        print("SUCCESS! Nemotron Cloud API is OPERATIONAL")
        print("="*80)

        print("\nNemotron Response:")
        print("-"*80)
        print(result['choices'][0]['message']['content'])

        print("\n" + "="*80)
        print("Model Info:")
        print(f"  Model: {result.get('model', 'N/A')}")
        print(f"  Tokens: {result.get('usage', {})}")
        print("="*80)

    else:
        print("\n" + "="*80)
        print("FAILED")
        print("="*80)
        print(f"Status: {response.status_code}")
        print(f"Response: {response.text[:500]}")

except Exception as e:
    print("\n" + "="*80)
    print("ERROR")
    print("="*80)
    print(f"Exception: {e}")
    import traceback
    traceback.print_exc()

print("\n" + "="*80)
print("For more info: https://build.nvidia.com/nvidia/nemotron-nano-12b-v2-vl")
print("="*80)
