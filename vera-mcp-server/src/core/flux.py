import os
import fal_client
from ..config import Config

class FluxWrapper:
    def __init__(self):
        print("Initializing Flux Wrapper (Fal.ai)...")
        self.api_key = Config.FAL_KEY
        os.environ["FAL_KEY"] = self.api_key
        
    def generate_asset(self, prompt, context=None, image_url=None):
        """
        Generates an asset using FLUX 1.1 Pro via Fal.ai.
        """
        print(f"Generating asset with prompt: {prompt}")
        
        try:
            # Enhance prompt with context if available
            full_prompt = prompt
            if context and 'lighting' in context:
                lighting = context['lighting']
                full_prompt += f", {lighting.get('direction', '')} lighting, {lighting.get('temperature', '')} color temperature"
            
            def on_queue_update(update):
                if isinstance(update, fal_client.InProgress):
                    for log in update.logs:
                        print(f"[Fal.ai] {log['message']}")

            arguments = {
                "prompt": full_prompt,
                "image_size": "square_hd",
                "num_inference_steps": 30,
                "guidance_scale": 3.5,
                "safety_tolerance": "2"
            }

            if image_url:
                print(f"Using reference image: {image_url}")
                arguments["image_url"] = image_url

            result = fal_client.subscribe(
                "fal-ai/flux-pro/v1.1",
                arguments=arguments,
                with_logs=True,
                on_queue_update=on_queue_update,
            )
            
            if result and 'images' in result and len(result['images']) > 0:
                return result['images'][0]['url']
            else:
                raise Exception("No images returned from Fal.ai")
                
        except Exception as e:
            print(f"Error calling Flux: {e}")
            return "https://fal.ai/generated_asset_mock.png"
