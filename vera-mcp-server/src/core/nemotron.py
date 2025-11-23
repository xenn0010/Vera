import requests
import json
from ..config import Config
from ..utils.image_utils import encode_image_to_base64

class NemotronWrapper:
    def __init__(self):
        print("Initializing Nemotron Wrapper (NVIDIA NIM)...")
        self.api_key = Config.NEMOTRON_API_KEY
        self.endpoint = Config.NEMOTRON_ENDPOINT
        
    def analyze_scene(self, frame_path, mask_path=None):
        """
        Analyzes the scene using Nemotron-Nano-12B-VL.
        """
        print(f"Analyzing scene: {frame_path}")
        
        try:
            image_b64 = encode_image_to_base64(frame_path)
            
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
                "Accept": "application/json"
            }
            
            payload = {
                "model": "nvidia/nemotron-nano-12b-v2-vl",
                "messages": [
                    {
                        "role": "user",
                        "content": [
                            {
                                "type": "text",
                                "text": "Analyze this image for video compositing. Describe the lighting direction, color temperature, perspective angle, and dominant colors. Return as JSON."
                            },
                            {
                                "type": "image_url",
                                "image_url": {
                                    "url": image_b64
                                }
                            }
                        ]
                    }
                ],
                "max_tokens": 1024,
                "temperature": 0.1
            }
            
            # If running locally/docker without https, might need to adjust endpoint
            url = f"{self.endpoint}/chat/completions"
            
            response = requests.post(url, headers=headers, json=payload)
            response.raise_for_status()
            
            result = response.json()
            content = result['choices'][0]['message']['content']
            
            # In a real scenario, we'd parse the JSON string from 'content'
            # For now, we return the raw content or a structured mock if parsing fails
            return {"analysis": content}
            
        except Exception as e:
            print(f"Error calling Nemotron: {e}")
            # Fallback for demo purposes
            return {
                "lighting": {"direction": "unknown", "temperature": "neutral"},
                "perspective": {"angle": "eye-level"},
                "error": str(e)
            }
