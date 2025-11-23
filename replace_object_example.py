"""
Example: Replace objects in video with AI-generated content
Replace blue car with red Ferrari using SAM3 + FLUX.1
"""
import os
from dotenv import load_dotenv
from aeternus_orchestrator import AETERNUSOrchestrator

load_dotenv()


def simple_replacement():
    """Simple example: Replace blue car with red Ferrari"""
    orchestrator = AETERNUSOrchestrator(
        anthropic_api_key=os.getenv("ANTHROPIC_API_KEY"),
        fal_api_key=os.getenv("FAL_KEY"),
        sam3_api_url=os.getenv("SAM3_API_URL")
    )

    task = """
    I have a video at /home/yab/Downloads/ytvideo.mp4 with a blue car.
    Replace the blue car with a red Ferrari sports car (photorealistic, studio lighting).
    Save the output to /home/yab/Downloads/ferrari_video.mp4
    """

    print("Starting video replacement...")
    result = orchestrator.execute(task)
    print(f"\nResult: {result}")


def complex_replacement():
    """Complex example: Multiple transformations"""
    orchestrator = AETERNUSOrchestrator(
        anthropic_api_key=os.getenv("ANTHROPIC_API_KEY"),
        fal_api_key=os.getenv("FAL_KEY"),
        sam3_api_url=os.getenv("SAM3_API_URL")
    )

    task = """
    Transform this video:
    1. Video path: /home/yab/Downloads/ytvideo.mp4
    2. Find the blue car
    3. Replace it with a futuristic cyberpunk hovercar with neon lights,
       photorealistic, 8k detail, dramatic lighting
    4. Save output to /home/yab/Downloads/cyberpunk_video.mp4
    """

    print("Starting complex video transformation...")
    result = orchestrator.execute(task)
    print(f"\nResult: {result}")


def background_replacement():
    """Replace background objects"""
    orchestrator = AETERNUSOrchestrator(
        anthropic_api_key=os.getenv("ANTHROPIC_API_KEY"),
        fal_api_key=os.getenv("FAL_KEY"),
        sam3_api_url=os.getenv("SAM3_API_URL")
    )

    task = """
    In video /path/to/street_scene.mp4:
    - Segment all the buildings
    - Replace them with futuristic glass skyscrapers
    - Make it look like a sci-fi city
    - Save to /path/to/scifi_city.mp4
    """

    result = orchestrator.execute(task)
    print(f"\nResult: {result}")


if __name__ == "__main__":
    print("=" * 80)
    print("AETERNUS Video Object Replacement Examples")
    print("=" * 80)

    print("\n\nExample 1: Replace Blue Car with Red Ferrari")
    print("-" * 80)
    simple_replacement()

    print("\n\nExample 2: Replace Car with Cyberpunk Hovercar")
    print("-" * 80)
    complex_replacement()
