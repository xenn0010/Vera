"""
Example usage of AETERNUS Orchestrator
Demonstrates Claude coordinating SAM3, FLUX.1, and Nemotron models
"""
import os
from dotenv import load_dotenv
from aeternus_orchestrator import AETERNUSOrchestrator

load_dotenv()


def example_video_segmentation():
    """Example: Segment blue car from video"""
    orchestrator = AETERNUSOrchestrator(
        anthropic_api_key=os.getenv("ANTHROPIC_API_KEY"),
        fal_api_key=os.getenv("FAL_KEY"),
        sam3_api_url=os.getenv("SAM3_API_URL")
    )

    task = """
    I have a video at /home/yab/Downloads/ytvideo.mp4 with a blue car in it.
    Please segment the blue car from the video and tell me how many frames it appears in.
    """

    result = orchestrator.execute(task)
    print(result)


def example_image_generation():
    """Example: Generate image with FLUX.1"""
    orchestrator = AETERNUSOrchestrator(
        anthropic_api_key=os.getenv("ANTHROPIC_API_KEY"),
        fal_api_key=os.getenv("FAL_KEY")
    )

    task = """
    Generate a photorealistic image of a futuristic cyberpunk city at sunset.
    The image should have neon lights, flying cars, and towering skyscrapers.
    Make it square HD resolution.
    """

    result = orchestrator.execute(task)
    print(result)


def example_image_analysis():
    """Example: Analyze image with Nemotron"""
    orchestrator = AETERNUSOrchestrator(
        anthropic_api_key=os.getenv("ANTHROPIC_API_KEY"),
        fal_api_key=os.getenv("FAL_KEY"),
        nemotron_api_key=os.getenv("NEMOTRON_API_KEY"),
        nemotron_api_url=os.getenv("NEMOTRON_API_URL", "http://0.0.0.0:8000")
    )

    task = """
    Analyze this image and provide a detailed description:
    https://upload.wikimedia.org/wikipedia/commons/thumb/d/dd/Gfp-wisconsin-madison-the-nature-boardwalk.jpg/2560px-Gfp-wisconsin-madison-the-nature-boardwalk.jpg
    """

    result = orchestrator.execute(task)
    print(result)


def example_complex_workflow():
    """Example: Complex multi-model workflow"""
    orchestrator = AETERNUSOrchestrator(
        anthropic_api_key=os.getenv("ANTHROPIC_API_KEY"),
        fal_api_key=os.getenv("FAL_KEY"),
        sam3_api_url=os.getenv("SAM3_API_URL"),
        nemotron_api_key=os.getenv("NEMOTRON_API_KEY")
    )

    task = """
    I want to create a composite image workflow:

    1. First, analyze this image to understand what's in it:
       https://example.com/source_image.jpg

    2. Based on the analysis, generate a new artistic interpretation
       using FLUX.1 with a cyberpunk aesthetic

    3. Tell me what you created and why
    """

    result = orchestrator.execute(task)
    print(result)


def example_image_editing():
    """Example: Edit existing image with FLUX.1"""
    orchestrator = AETERNUSOrchestrator(
        anthropic_api_key=os.getenv("ANTHROPIC_API_KEY"),
        fal_api_key=os.getenv("FAL_KEY")
    )

    task = """
    Edit this image to add dramatic sunset lighting:
    https://example.com/original_image.jpg

    Make the sky orange and purple, add long shadows, and enhance the warm tones.
    """

    result = orchestrator.execute(task)
    print(result)


if __name__ == "__main__":
    print("AETERNUS Orchestrator Examples")
    print("=" * 60)

    print("\nExample 1: Video Segmentation with SAM3")
    print("-" * 60)
    example_video_segmentation()

    print("\n\nExample 2: Image Generation with FLUX.1")
    print("-" * 60)
    example_image_generation()

    print("\n\nExample 3: Image Analysis with Nemotron")
    print("-" * 60)
    example_image_analysis()

    print("\n\nExample 4: Complex Multi-Model Workflow")
    print("-" * 60)
    example_complex_workflow()

    print("\n\nExample 5: Image Editing with FLUX.1")
    print("-" * 60)
    example_image_editing()
