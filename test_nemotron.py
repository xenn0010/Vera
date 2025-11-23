"""
Test NVIDIA Nemotron Vision-Language Model
"""
import requests
import json

print("="*80)
print("NVIDIA Nemotron nano 12B v2 VL Test")
print("="*80)

# Test with a public image
test_image_url = "https://upload.wikimedia.org/wikipedia/commons/thumb/d/dd/Gfp-wisconsin-madison-the-nature-boardwalk.jpg/2560px-Gfp-wisconsin-madison-the-nature-boardwalk.jpg"

print(f"\nTest Image: {test_image_url}")
print("\nSending request to Nemotron API...")

headers = {
    'Accept': 'application/json',
    'Content-Type': 'application/json'
}

data = {
    "model": "nvidia/nemotron-nano-12b-v2-vl",
    "messages": [
        {
            "role": "user",
            "content": [
                {
                    "type": "text",
                    "text": "Describe this image in detail. What do you see?"
                },
                {
                    "type": "image_url",
                    "image_url": {
                        "url": test_image_url
                    }
                }
            ]
        }
    ],
    "max_tokens": 1024
}

# Try local endpoint first
endpoints = [
    "http://0.0.0.0:8000/v1/chat/completions",
    "http://134.199.203.91:8000/v1/chat/completions",
    "http://localhost:8000/v1/chat/completions"
]

success = False
for endpoint in endpoints:
    print(f"\nTrying endpoint: {endpoint}")
    try:
        response = requests.post(
            endpoint,
            headers=headers,
            json=data,
            timeout=30
        )

        if response.status_code == 200:
            result = response.json()
            print(f"\n{'='*80}")
            print("SUCCESS!")
            print(f"{'='*80}")
            print(f"\nEndpoint: {endpoint}")
            print(f"\nNemotron Response:")
            print("-"*80)

            content = result['choices'][0]['message']['content']
            print(content)

            print("\n" + "="*80)
            print("Model Info:")
            print(f"  Model: {result.get('model', 'N/A')}")
            print(f"  Tokens used: {result.get('usage', {}).get('total_tokens', 'N/A')}")

            success = True
            break

        else:
            print(f"  ✗ HTTP {response.status_code}: {response.text[:200]}")

    except requests.exceptions.ConnectionError:
        print(f"  ✗ Connection refused")
    except requests.exceptions.Timeout:
        print(f"  ✗ Timeout")
    except Exception as e:
        print(f"  ✗ Error: {e}")

if not success:
    print("\n" + "="*80)
    print("FAILED: Could not connect to Nemotron API")
    print("="*80)
    print("\nTroubleshooting:")
    print("1. Check if Nemotron Docker container is running:")
    print("   docker ps | grep nemotron")
    print("\n2. Start Nemotron container:")
    print("   docker run -d -p 8000:8000 --gpus all nvcr.io/nvidia/nemotron-nano-12b-v2-vl:latest")
    print("\n3. Check if running on AMD server:")
    print("   ssh root@134.199.203.91 'docker ps'")
else:
    print("\n" + "="*80)
    print("Nemotron Vision-Language Model is OPERATIONAL")
    print("="*80)
