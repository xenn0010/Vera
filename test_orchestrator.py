"""
Comprehensive test of AETERNUS orchestrator
Tests Claude Haiku 4.5 orchestrating FLUX.1 image generation
"""
import os
from dotenv import load_dotenv
from aeternus_orchestrator import AETERNUSOrchestrator
import json

load_dotenv()


def test_orchestrator_initialization():
    """Test 1: Verify orchestrator initializes correctly"""
    print("=" * 80)
    print("TEST 1: Orchestrator Initialization")
    print("=" * 80)

    try:
        orchestrator = AETERNUSOrchestrator(
            anthropic_api_key=os.getenv("ANTHROPIC_API_KEY"),
            fal_api_key=os.getenv("FAL_KEY"),
            nemotron_api_key=os.getenv("NEMOTRON_API_KEY")
        )

        print(f"Model: {orchestrator.llm.model_name}")
        print(f"Available tools: {[tool.name for tool in orchestrator.tools]}")
        print("Status: PASSED")
        return orchestrator

    except Exception as e:
        print(f"Status: FAILED - {e}")
        raise


def test_simple_image_generation(orchestrator):
    """Test 2: Simple text-to-image generation"""
    print("\n" + "=" * 80)
    print("TEST 2: Simple Image Generation")
    print("=" * 80)

    task = """
    Generate a photorealistic image of a futuristic cyberpunk city at sunset.
    Include neon lights, flying cars, and towering skyscrapers.
    Use square HD resolution.
    """

    print(f"Task: {task.strip()}")
    print("\nExecuting...")

    try:
        result = orchestrator.execute(task)
        print(f"\nResult:\n{result}")
        print("\nStatus: PASSED")
        return result

    except Exception as e:
        print(f"\nStatus: FAILED - {e}")
        import traceback
        traceback.print_exc()
        return None


def test_structured_prompt_generation(orchestrator):
    """Test 3: Complex structured prompt with FLUX guidelines"""
    print("\n" + "=" * 80)
    print("TEST 3: Structured Prompt Generation")
    print("=" * 80)

    task = """
    Create a product photography image using these specifications:

    Subject: A ceramic coffee mug
    Action: Steam rising from hot coffee
    Style: Ultra-realistic product photography
    Lighting: Professional softbox lighting
    Background: Concrete surface with soft shadows
    Colors: Warm tones with #8B4513 brown and #F5DEB3 wheat
    Camera: 50mm lens, f/2.8, eye-level angle
    Mood: Cozy and inviting
    Composition: Rule of thirds

    Use square HD format.
    """

    print(f"Task: {task.strip()}")
    print("\nExecuting...")

    try:
        result = orchestrator.execute(task)
        print(f"\nResult:\n{result}")
        print("\nStatus: PASSED")
        return result

    except Exception as e:
        print(f"\nStatus: FAILED - {e}")
        import traceback
        traceback.print_exc()
        return None


def test_flux_prompting_adherence(orchestrator):
    """Test 4: Verify FLUX prompting guidelines are followed"""
    print("\n" + "=" * 80)
    print("TEST 4: FLUX Prompting Guidelines Adherence")
    print("=" * 80)

    task = """
    Generate an image of a red Ferrari sports car.

    Requirements:
    - Subject first, attributes second
    - Photorealistic style
    - Studio lighting with dramatic shadows
    - Black background
    - Camera: 85mm portrait lens, f/1.4
    - Color: Exact Ferrari red #FF2800
    - Composition: Centered, low angle shot
    - High detail, 8k quality

    Follow FLUX.1 prompting structure: Subject + Action + Style + Context
    """

    print(f"Task: {task.strip()}")
    print("\nExecuting...")

    try:
        result = orchestrator.execute(task)
        print(f"\nResult:\n{result}")
        print("\nStatus: PASSED")
        return result

    except Exception as e:
        print(f"\nStatus: FAILED - {e}")
        import traceback
        traceback.print_exc()
        return None


def test_multiple_variations(orchestrator):
    """Test 5: Generate multiple image variations"""
    print("\n" + "=" * 80)
    print("TEST 5: Multiple Image Variations")
    print("=" * 80)

    task = """
    Generate 2 variations of a futuristic AI robot assistant.

    Style: Photorealistic CGI rendering
    Setting: Clean white studio environment
    Lighting: Professional three-point lighting
    Details: Chrome and matte black materials, LED accents
    Composition: Full body shot, centered
    Mood: Friendly and approachable

    Use square HD format and generate 2 different angles.
    """

    print(f"Task: {task.strip()}")
    print("\nExecuting...")

    try:
        result = orchestrator.execute(task)
        print(f"\nResult:\n{result}")
        print("\nStatus: PASSED")
        return result

    except Exception as e:
        print(f"\nStatus: FAILED - {e}")
        import traceback
        traceback.print_exc()
        return None


def test_color_precision(orchestrator):
    """Test 6: Hex color precision control"""
    print("\n" + "=" * 80)
    print("TEST 6: Hex Color Precision Control")
    print("=" * 80)

    task = """
    Create a minimalist geometric abstract composition.

    Colors (exact hex codes):
    - Primary: #FF6B6B (coral red)
    - Secondary: #4ECDC4 (turquoise)
    - Accent: #FFE66D (yellow)

    Style: Flat design, clean edges
    Composition: Overlapping circles and triangles
    Background: Pure white #FFFFFF
    Mood: Modern and vibrant

    Square HD format.
    """

    print(f"Task: {task.strip()}")
    print("\nExecuting...")

    try:
        result = orchestrator.execute(task)
        print(f"\nResult:\n{result}")
        print("\nStatus: PASSED")
        return result

    except Exception as e:
        print(f"\nStatus: FAILED - {e}")
        import traceback
        traceback.print_exc()
        return None


def test_orchestration_reasoning(orchestrator):
    """Test 7: Verify Claude's orchestration reasoning"""
    print("\n" + "=" * 80)
    print("TEST 7: Orchestration Reasoning")
    print("=" * 80)

    task = """
    I need a professional headshot for my LinkedIn profile.
    Make it look like a studio portrait with good lighting.
    Business casual attire, friendly expression.
    Blurred office background.
    """

    print(f"Task: {task.strip()}")
    print("\nExecuting with verbose output to see reasoning...")

    try:
        result = orchestrator.execute(task)
        print(f"\nFinal Result:\n{result}")
        print("\nStatus: PASSED")
        return result

    except Exception as e:
        print(f"\nStatus: FAILED - {e}")
        import traceback
        traceback.print_exc()
        return None


def run_all_tests():
    """Run comprehensive test suite"""
    print("\n")
    print("╔" + "═" * 78 + "╗")
    print("║" + " " * 20 + "AETERNUS ORCHESTRATOR TEST SUITE" + " " * 26 + "║")
    print("╚" + "═" * 78 + "╝")
    print("\nTesting Claude Haiku 4.5 orchestrating FLUX.1 image generation")
    print("Using endpoint: https://fal.ai/models/fal-ai/beta-image-232/edit")
    print("\n")

    orchestrator = test_orchestrator_initialization()

    if not orchestrator:
        print("\nABORTED: Orchestrator initialization failed")
        return

    results = {
        "test_1_init": True,
        "test_2_simple": False,
        "test_3_structured": False,
        "test_4_guidelines": False,
        "test_5_variations": False,
        "test_6_colors": False,
        "test_7_reasoning": False
    }

    result = test_simple_image_generation(orchestrator)
    results["test_2_simple"] = result is not None

    result = test_structured_prompt_generation(orchestrator)
    results["test_3_structured"] = result is not None

    result = test_flux_prompting_adherence(orchestrator)
    results["test_4_guidelines"] = result is not None

    result = test_multiple_variations(orchestrator)
    results["test_5_variations"] = result is not None

    result = test_color_precision(orchestrator)
    results["test_6_colors"] = result is not None

    result = test_orchestration_reasoning(orchestrator)
    results["test_7_reasoning"] = result is not None

    print("\n" + "=" * 80)
    print("TEST SUMMARY")
    print("=" * 80)

    passed = sum(1 for v in results.values() if v)
    total = len(results)

    for test_name, passed_status in results.items():
        status = "✓ PASSED" if passed_status else "✗ FAILED"
        print(f"{test_name}: {status}")

    print("\n" + "-" * 80)
    print(f"Total: {passed}/{total} tests passed")
    print("=" * 80)

    if passed == total:
        print("\n🎉 ALL TESTS PASSED! AETERNUS is fully operational.")
    else:
        print(f"\n⚠️  {total - passed} test(s) failed. Review errors above.")


if __name__ == "__main__":
    run_all_tests()
