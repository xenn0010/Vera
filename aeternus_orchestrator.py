"""
AETERNUS - AI Orchestrator with Claude, SAM3, FLUX.1, and Nemotron
Integrates multiple AI models via MCP servers with LangChain orchestration
Includes video compositing: replace objects in video with AI-generated content
"""
import os
from typing import List, Dict, Any, Optional
from anthropic import Anthropic
import requests
import fal_client
from langchain_core.tools import tool
from langchain_anthropic import ChatAnthropic
from video_compositor import VideoCompositor


class AETERNUSOrchestrator:
    def __init__(
        self,
        anthropic_api_key: str,
        fal_api_key: str,
        sam3_api_url: Optional[str] = None,
        nemotron_api_url: str = "http://0.0.0.0:8000",
        nemotron_api_key: Optional[str] = None
    ):
        self.anthropic_client = Anthropic(api_key=anthropic_api_key)
        self.sam3_api_url = sam3_api_url
        self.nemotron_api_url = nemotron_api_url
        self.nemotron_api_key = nemotron_api_key

        os.environ["FAL_KEY"] = fal_api_key

        self.llm = ChatAnthropic(
            model="claude-haiku-4-5-20251001",
            api_key=anthropic_api_key,
            temperature=0
        )

        if self.sam3_api_url:
            self.compositor = VideoCompositor(
                sam3_api_url=self.sam3_api_url,
                fal_api_key=fal_api_key
            )
        else:
            self.compositor = None

        self.tools = self._create_tools()

    def _create_tools(self) -> List:
        """Create tools for Claude"""
        tools = []

        if self.sam3_api_url:
            tools.extend([
                {
                    "name": "sam3_upload_video",
                    "description": "Upload a video file to SAM3 for segmentation. Input: video file path. Returns: session_id, total_frames, fps, resolution",
                    "input_schema": {
                        "type": "object",
                        "properties": {
                            "video_path": {"type": "string", "description": "Path to video file"}
                        },
                        "required": ["video_path"]
                    }
                },
                Tool(
                    name="sam3_segment_video",
                    func=self._sam3_segment_video,
                    description="Segment video with text prompt using SAM3. Input: JSON with session_id, text_prompt, frame_index. Returns: objects_found, object_ids, confidence_scores"
                ),
                Tool(
                    name="sam3_segment_image",
                    func=self._sam3_segment_image,
                    description="Segment image with text prompt using SAM3. Input: JSON with image_path, text_prompt. Returns: objects_found, masks, scores, boxes"
                ),
                Tool(
                    name="sam3_close_session",
                    func=self._sam3_close_session,
                    description="Close SAM3 video session. Input: session_id. Returns: status"
                ),
                Tool(
                    name="replace_object_in_video",
                    func=self._replace_object_in_video,
                    description="Replace an object in video with AI-generated content. Input: JSON with video_path, object_to_replace (text prompt), replacement_prompt (FLUX.1 prompt), output_path. Example: Replace 'blue car' with 'red Ferrari, photorealistic'. Returns: success status and output path"
                )
            ])

        tools.append(
            Tool(
                name="flux_generate_image",
                func=self._flux_generate_image,
                description="Generate or edit an image using FLUX.1 model. Input: JSON with prompt, image_urls (optional for editing), guidance_scale, num_images, image_size. Returns: generated image URLs"
            )
        )

        if self.nemotron_api_key:
            tools.append(
                Tool(
                    name="nemotron_vision",
                    func=self._nemotron_vision,
                    description="Analyze images using NVIDIA Nemotron nano VL model. Input: JSON with prompt and image_url. Returns: text analysis of the image"
                )
            )

        return tools

    def _create_agent(self) -> AgentExecutor:
        """Create LangChain agent with Claude as orchestrator"""
        prompt = ChatPromptTemplate.from_messages([
            ("system", """You are AETERNUS, an advanced AI orchestrator with access to multiple specialized AI models:

1. SAM3 (Segment Anything Model 3) - Video/image segmentation with text prompts
2. FLUX.1 - Image generation and editing (fal-ai/beta-image-232/edit)
3. Nemotron - Vision-language model for image analysis

Your role is to coordinate these models to accomplish complex multimodal tasks.

When a user requests a task:
1. Analyze which models are needed
2. Plan the execution sequence
3. Use the appropriate tools in the correct order
4. Synthesize results into a coherent response

Always explain your reasoning before using tools.

## FLUX.1 PROMPTING GUIDELINES (CRITICAL)

When generating prompts for FLUX.1, follow these principles:

**Structure:** Subject + Action + Style + Context
**Order:** Core subject first, attributes second
**Specificity:** More detail = more control
**Positive only:** Describe what exists, NOT what to exclude

**Example:** "ceramic mug with steam rising, ultra-realistic product photography, softbox lighting on concrete surface"

**For JSON control (optional for deterministic results):**
{
  "scene": "global setting",
  "subjects": [{"type": "object", "description": "attributes", "pose": "action", "position": "foreground"}],
  "style": "rendering approach",
  "color_palette": ["#hex1", "#hex2", "#hex3"],
  "lighting": "lighting description",
  "mood": "emotional tone",
  "background": "environmental backdrop",
  "composition": "rule of thirds",
  "camera": {"angle": "eye-level", "distance": "medium", "lens": "50mm", "f-number": "f/2.8"},
  "effects": ["film grain"]
}

**Color Control:** Use hex codes (#FF0000) for precise colors
**Typography:** Specify exact text strings, font style, placement
**Multi-language:** Prompt language = output language
**Image editing:** Accepts up to 6 reference images

**NO negative prompts supported.**"""),
            ("human", "{input}"),
            ("placeholder", "{agent_scratchpad}")
        ])

        agent = create_structured_chat_agent(self.llm, self.tools, prompt)
        return AgentExecutor(agent=agent, tools=self.tools, verbose=True)

    def _sam3_upload_video(self, video_path: str) -> Dict[str, Any]:
        """Upload video to SAM3 API"""
        with open(video_path, 'rb') as f:
            files = {'file': f}
            response = requests.post(
                f"{self.sam3_api_url}/upload_video",
                files=files
            )
            response.raise_for_status()
            return response.json()

    def _sam3_segment_video(self, input_json: str) -> Dict[str, Any]:
        """Segment video with SAM3"""
        import json
        params = json.loads(input_json)

        data = {
            'session_id': params['session_id'],
            'text_prompt': params['text_prompt'],
            'frame_index': params.get('frame_index', 0)
        }

        response = requests.post(
            f"{self.sam3_api_url}/segment_video",
            data=data
        )
        response.raise_for_status()
        return response.json()

    def _sam3_segment_image(self, input_json: str) -> Dict[str, Any]:
        """Segment image with SAM3"""
        import json
        params = json.loads(input_json)

        with open(params['image_path'], 'rb') as f:
            files = {'file': f}
            data = {'text_prompt': params['text_prompt']}
            response = requests.post(
                f"{self.sam3_api_url}/segment_image",
                files=files,
                data=data
            )
            response.raise_for_status()
            return response.json()

    def _sam3_close_session(self, session_id: str) -> Dict[str, Any]:
        """Close SAM3 session"""
        data = {'session_id': session_id}
        response = requests.post(
            f"{self.sam3_api_url}/close_session",
            data=data
        )
        response.raise_for_status()
        return response.json()

    def _flux_generate_image(self, input_json: str) -> Dict[str, Any]:
        """Generate/edit image with FLUX.1"""
        import json
        params = json.loads(input_json)

        arguments = {
            "prompt": params['prompt'],
            "guidance_scale": params.get('guidance_scale', 2.5),
            "num_inference_steps": params.get('num_inference_steps', 30),
            "image_size": params.get('image_size', 'square_hd'),
            "num_images": params.get('num_images', 1),
            "enable_safety_checker": params.get('enable_safety_checker', True),
            "output_format": params.get('output_format', 'png')
        }

        if 'image_urls' in params:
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
            "images": result.get('images', []),
            "prompt": result.get('prompt', params['prompt']),
            "seed": result.get('seed')
        }

    def _nemotron_vision(self, input_json: str) -> str:
        """Analyze image with Nemotron VL"""
        import json
        params = json.loads(input_json)

        headers = {
            'Accept': 'application/json',
            'Content-Type': 'application/json'
        }

        if self.nemotron_api_key:
            headers['Authorization'] = f'Bearer {self.nemotron_api_key}'

        data = {
            "model": "nvidia/nemotron-nano-12b-v2-vl",
            "messages": [
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "text",
                            "text": params['prompt']
                        },
                        {
                            "type": "image_url",
                            "image_url": {
                                "url": params['image_url']
                            }
                        }
                    ]
                }
            ],
            "max_tokens": params.get('max_tokens', 1024)
        }

        response = requests.post(
            f"{self.nemotron_api_url}/v1/chat/completions",
            headers=headers,
            json=data
        )
        response.raise_for_status()
        result = response.json()

        return result['choices'][0]['message']['content']

    def _replace_object_in_video(self, input_json: str) -> Dict[str, Any]:
        """Replace object in video with AI-generated content"""
        import json
        params = json.loads(input_json)

        if not self.compositor:
            return {
                "success": False,
                "error": "SAM3 API URL not configured. Cannot perform video compositing."
            }

        result = self.compositor.process_video_with_replacement(
            video_path=params['video_path'],
            output_path=params['output_path'],
            object_to_replace=params['object_to_replace'],
            replacement_prompt=params['replacement_prompt'],
            reference_frame_index=params.get('reference_frame_index', 0),
            image_size=params.get('image_size', 'square_hd'),
            blend_edges=params.get('blend_edges', True)
        )

        return result

    def execute(self, task: str) -> str:
        """Execute task using Claude orchestrator"""
        result = self.agent.invoke({"input": task})
        return result['output']


if __name__ == "__main__":
    import sys

    anthropic_api_key = os.getenv("ANTHROPIC_API_KEY")
    fal_api_key = os.getenv("FAL_KEY")
    sam3_api_url = os.getenv("SAM3_API_URL")
    nemotron_api_key = os.getenv("NEMOTRON_API_KEY")

    if not anthropic_api_key:
        print("ERROR: ANTHROPIC_API_KEY environment variable not set")
        sys.exit(1)

    if not fal_api_key:
        print("ERROR: FAL_KEY environment variable not set")
        sys.exit(1)

    orchestrator = AETERNUSOrchestrator(
        anthropic_api_key=anthropic_api_key,
        fal_api_key=fal_api_key,
        sam3_api_url=sam3_api_url,
        nemotron_api_key=nemotron_api_key
    )

    print("AETERNUS Orchestrator initialized")
    print(f"Available tools: {[tool.name for tool in orchestrator.tools]}")
    print("\nExample tasks:")
    print('1. orchestrator.execute("Segment the blue car from video at /path/to/video.mp4")')
    print('2. orchestrator.execute("Generate an image of a futuristic city at sunset")')
    print('3. orchestrator.execute("Analyze this image and tell me what you see: https://example.com/image.jpg")')
