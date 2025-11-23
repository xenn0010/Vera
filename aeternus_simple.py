"""
AETERNUS - Simplified orchestrator using Anthropic native tool calling
Claude Haiku 4.5 orchestrating FLUX.1 image generation + Gemini video analysis + SAM3 segmentation
"""
import os
import json
import requests
from anthropic import Anthropic
import fal_client
from google import genai


class AETERNUSSimple:
    def __init__(self, anthropic_api_key: str, fal_api_key: str, gemini_api_key: str, sam3_api_url: str = None):
        self.client = Anthropic(api_key=anthropic_api_key)
        os.environ["FAL_KEY"] = fal_api_key
        self.gemini_client = genai.Client(api_key=gemini_api_key)
        self.sam3_api_url = sam3_api_url

        self.tools = [
            {
                "name": "flux_generate_image",
                "description": "Generate images using FLUX.1 model at fal-ai/beta-image-232/edit. Follow FLUX prompting guidelines: Subject + Action + Style + Context. Use hex colors for precision. NO negative prompts supported.",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "prompt": {
                            "type": "string",
                            "description": "Detailed image prompt following structure: Subject + Action + Style + Context. Example: 'ceramic mug with steam rising, ultra-realistic product photography, softbox lighting on concrete surface'"
                        },
                        "image_urls": {
                            "type": "array",
                            "items": {"type": "string"},
                            "description": "Optional: Array of up to 6 reference image URLs for editing"
                        },
                        "guidance_scale": {
                            "type": "number",
                            "description": "Guidance scale (0-20), default 2.5"
                        },
                        "num_images": {
                            "type": "integer",
                            "description": "Number of images to generate (1-4), default 1"
                        },
                        "image_size": {
                            "type": "string",
                            "description": "Image size: square_hd, square, portrait_4_3, landscape_4_3, portrait_16_9, landscape_16_9",
                            "enum": ["square_hd", "square", "portrait_4_3", "landscape_4_3", "portrait_16_9", "landscape_16_9"]
                        }
                    },
                    "required": ["prompt"]
                }
            },
            {
                "name": "gemini_analyze_video",
                "description": "Analyze video scene for physics, lighting, and context. CRITICAL: Always request detailed lighting analysis (direction, intensity, color temperature), shadows, reflections, and physical properties. Use for understanding scene physics before generating replacement objects.",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "video_url": {
                            "type": "string",
                            "description": "URL of the video to analyze"
                        },
                        "video_path": {
                            "type": "string",
                            "description": "Local file path to video"
                        },
                        "prompt": {
                            "type": "string",
                            "description": "Analysis instruction focusing on: lighting direction/intensity/color, shadows, reflections, material properties, physics, camera angle, background context. Example: 'Analyze the lighting in this scene: direction, intensity, color temperature, shadows cast, and how light interacts with the car'"
                        }
                    },
                    "required": ["prompt"]
                }
            },
            {
                "name": "sam3_segment_object",
                "description": "Segment and track objects in video using SAM3. Returns pixel-perfect masks for precise object extraction. Use this FIRST to identify the object to replace, then use Gemini to analyze the scene physics.",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "video_path": {
                            "type": "string",
                            "description": "Path to video file"
                        },
                        "prompt": {
                            "type": "string",
                            "description": "Text description of object to segment. Examples: 'red car', 'person with blue shirt', 'dog'"
                        },
                        "frames": {
                            "type": "array",
                            "items": {"type": "integer"},
                            "description": "Optional: Specific frame numbers to segment. If omitted, segments all frames."
                        }
                    },
                    "required": ["video_path", "prompt"]
                }
            }
        ]

    def _execute_tool(self, tool_name: str, tool_input: dict) -> dict:
        """Execute tool and return result"""
        if tool_name == "flux_generate_image":
            return self._flux_generate_image(tool_input)
        elif tool_name == "gemini_analyze_video":
            return self._gemini_analyze_video(tool_input)
        elif tool_name == "sam3_segment_object":
            return self._sam3_segment_object(tool_input)
        else:
            return {"error": f"Unknown tool: {tool_name}"}

    def _flux_generate_image(self, params: dict) -> dict:
        """Generate image with FLUX.1"""
        try:
            arguments = {
                "prompt": params['prompt'],
                "guidance_scale": params.get('guidance_scale', 2.5),
                "num_inference_steps": 30,
                "image_size": params.get('image_size', 'square_hd'),
                "num_images": params.get('num_images', 1),
                "enable_safety_checker": True,
                "output_format": "png"
            }

            if 'image_urls' in params and params['image_urls']:
                arguments['image_urls'] = params['image_urls']
                endpoint = "fal-ai/beta-image-232/edit"
            else:
                endpoint = "fal-ai/beta-image-232"

            result = fal_client.subscribe(
                endpoint,
                arguments=arguments,
                with_logs=True
            )

            return {
                "success": True,
                "images": [img['url'] for img in result.get('images', [])],
                "prompt_used": result.get('prompt', params['prompt']),
                "seed": result.get('seed')
            }

        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }

    def _gemini_analyze_video(self, params: dict) -> dict:
        """Analyze video with Gemini 2.5 Flash for physics and lighting"""
        try:
            prompt = params['prompt']

            if 'video_path' in params and params['video_path']:
                uploaded_file = self.gemini_client.files.upload(file=params['video_path'])
                video_part = uploaded_file
            elif 'video_url' in params and params['video_url']:
                from google.genai.types import Part
                video_part = Part.from_uri(
                    file_uri=params['video_url'],
                    mime_type="video/mp4"
                )
            else:
                return {
                    "success": False,
                    "error": "Either video_path or video_url must be provided"
                }

            response = self.gemini_client.models.generate_content(
                model="gemini-2.5-flash",
                contents=[prompt, video_part]
            )

            return {
                "success": True,
                "analysis": response.text,
                "model": "gemini-2.5-flash"
            }

        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }

    def _sam3_segment_object(self, params: dict) -> dict:
        """Segment object in video using SAM3 API"""
        try:
            if not self.sam3_api_url:
                return {
                    "success": False,
                    "error": "SAM3_API_URL not configured. Run SAM3_A100_API.ipynb on Google Colab first."
                }

            video_path = params['video_path']
            prompt = params['prompt']
            frames = params.get('frames', None)

            response = requests.post(
                f"{self.sam3_api_url}/segment_video",
                json={
                    "video_path": video_path,
                    "prompt": prompt,
                    "frames": frames
                },
                timeout=300
            )

            if response.status_code == 200:
                result = response.json()
                return {
                    "success": True,
                    "masks": result['masks'],
                    "boxes": result['boxes'],
                    "object_ids": result['object_ids'],
                    "message": f"Segmented '{prompt}' across {len(result['masks'])} frames"
                }
            else:
                return {
                    "success": False,
                    "error": f"SAM3 API error: {response.text}"
                }

        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }

    def execute(self, task: str) -> str:
        """Execute task using Claude orchestrator"""

        system_prompt = """You are AETERNUS, an AI orchestrator for physics-aware video object replacement.

## YOUR WORKFLOW (MANDATORY)

When asked to replace an object in a video:

1. **SAM3 Segmentation** - Use sam3_segment_object to extract pixel-perfect masks of the target object
2. **Gemini Physics Analysis** - Use gemini_analyze_video to analyze:
   - Lighting: direction, intensity, color temperature, hard/soft quality
   - Shadows: where they fall, intensity, softness
   - Reflections: on surfaces, in the object
   - Material properties: how light interacts
   - Camera angle and perspective
   - Background context and environment
3. **FLUX Generation** - Use flux_generate_image with physics-aware prompt based on Gemini's analysis
4. **Report** - Summarize what was generated and how physics were preserved

## PHYSICS-AWARE PROMPTING (CRITICAL)

FLUX prompts MUST include physics from Gemini analysis:

**Bad:** "red Ferrari"
**Good:** "red Ferrari #FF2800, daylight from upper left creating sharp shadows at 45 degrees, metallic paint with specular highlights on hood and roof, subtle reflection of blue sky on windshield, photographed at eye level with 50mm lens on concrete surface"

**Structure:**
1. Subject with precise color (hex codes)
2. Lighting direction + intensity + color temp
3. Shadow characteristics (angle, sharpness, opacity)
4. Material properties (matte/glossy/metallic)
5. Reflections and specular highlights
6. Camera angle matching original
7. Environmental context

## FLUX.1 TECHNICAL GUIDELINES

**Structure:** Subject + Action + Style + Context
**Order:** Core subject first, attributes second
**Specificity:** More detail = more control
**Positive only:** Describe what exists, NOT what to exclude

**For structured results:**
- scene: global setting
- subjects: [objects with descriptions, positions]
- style: rendering approach
- color_palette: exact hex codes like #FF0000
- lighting: direction, intensity, color temperature, shadows
- mood: emotional tone
- background: environmental backdrop
- composition: rule of thirds / centered / etc
- camera: {angle, distance, lens, f-number}
- effects: [post-processing]

**Color Control:** Use hex codes (#FF0000) for precise colors
**NO negative prompts supported.**

## SAM3 CAPABILITIES

- Text-based object segmentation: "red car", "person with blue shirt"
- Pixel-perfect masks across video frames
- Object tracking with consistent IDs
- Works on 270K+ concepts

## GEMINI ANALYSIS REQUIREMENTS

When calling gemini_analyze_video, ALWAYS request:
- Exact lighting direction (e.g., "upper right at 60 degrees")
- Light intensity (bright/moderate/dim)
- Color temperature (warm/cool/neutral, approximate Kelvin)
- Shadow characteristics (hard/soft, angle, opacity)
- Surface reflections and specular highlights
- Material interaction with light
- Camera perspective and angle
- Environmental lighting sources

Always explain your reasoning before calling tools."""

        messages = [{"role": "user", "content": task}]

        while True:
            response = self.client.messages.create(
                model="claude-haiku-4-5-20251001",
                max_tokens=4096,
                system=system_prompt,
                tools=self.tools,
                messages=messages
            )

            if response.stop_reason == "end_turn":
                final_text = ""
                for block in response.content:
                    if hasattr(block, 'text'):
                        final_text += block.text
                return final_text

            elif response.stop_reason == "tool_use":
                messages.append({"role": "assistant", "content": response.content})

                tool_results = []
                for block in response.content:
                    if block.type == "tool_use":
                        result = self._execute_tool(block.name, block.input)
                        tool_results.append({
                            "type": "tool_result",
                            "tool_use_id": block.id,
                            "content": json.dumps(result)
                        })

                messages.append({"role": "user", "content": tool_results})

            else:
                return f"Unexpected stop reason: {response.stop_reason}"


if __name__ == "__main__":
    from dotenv import load_dotenv
    load_dotenv()

    orchestrator = AETERNUSSimple(
        anthropic_api_key=os.getenv("ANTHROPIC_API_KEY"),
        fal_api_key=os.getenv("FAL_KEY"),
        gemini_api_key=os.getenv("GEMINI_API_KEY"),
        sam3_api_url=os.getenv("SAM3_API_URL")
    )

    print("AETERNUS Orchestrator initialized")
    print(f"Model: claude-haiku-4-5-20251001")
    print(f"Tools: {[tool['name'] for tool in orchestrator.tools]}")
    print(f"\nSAM3 API: {'Connected' if orchestrator.sam3_api_url else 'Not configured (run SAM3_A100_API.ipynb first)'}")
    print("\nReady for physics-aware video object replacement!")
