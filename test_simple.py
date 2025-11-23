"""
Comprehensive test of AETERNUS simple orchestrator
Tests Claude Haiku 4.5 orchestrating FLUX.1 image generation
"""
import os
from dotenv import load_dotenv
from aeternus_simple import AETERNUSSimple

load_dotenv()


def run_test(orchestrator, test_name, task):
    """Run a single test"""
    print("\n" + "=" * 80)
    print(f"TEST: {test_name}")
    print("=" * 80)
    print(f"Task: {task.strip()}")
    print("\nExecuting...")
    print("-" * 80)

    try:
        result = orchestrator.execute(task)
        print(f"\nResult:\n{result}")
        print("\n✓ PASSED")
        return True
    except Exception as e:
        print(f"\n✗ FAILED: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    print("\n╔" + "═" * 78 + "╗")
    print("║" + " " * 20 + "AETERNUS SIMPLE ORCHESTRATOR TEST" + " " * 25 + "║")
    print("╚" + "═" * 78 + "╝")
    print("\nClaude Haiku 4.5 → FLUX.1 (fal-ai/beta-image-232/edit)")
    print()

    orchestrator = AETERNUSSimple(
        anthropic_api_key=os.getenv("ANTHROPIC_API_KEY"),
        fal_api_key=os.getenv("FAL_KEY")
    )

    print("Orchestrator initialized")
    print(f"Model: claude-haiku-4-5-20251001")
    print(f"Tools: {[tool['name'] for tool in orchestrator.tools]}")

    results = {}

    results['test_1'] = run_test(
        orchestrator,
        "Simple Image Generation",
        """
        Generate a photorealistic image of a futuristic cyberpunk city at sunset.
        Include neon lights, flying cars, and towering skyscrapers.
        Use square HD resolution.
        """
    )

    results['test_2'] = run_test(
        orchestrator,
        "Structured Prompt with FLUX Guidelines",
        """
        Create a product photography image:

        Subject: Ceramic coffee mug
        Action: Steam rising from hot coffee
        Style: Ultra-realistic product photography
        Lighting: Professional softbox lighting
        Background: Concrete surface with soft shadows
        Colors: Warm tones with #8B4513 brown and #F5DEB3 wheat
        Camera: 50mm lens, f/2.8, eye-level angle
        Mood: Cozy and inviting
        Composition: Rule of thirds

        Square HD format.
        """
    )

    results['test_3'] = run_test(
        orchestrator,
        "Hex Color Precision",
        """
        Generate an image of a red Ferrari sports car.

        Requirements:
        - Photorealistic style
        - Studio lighting with dramatic shadows
        - Black background
        - Camera: 85mm portrait lens, f/1.4
        - Color: Exact Ferrari red #FF2800
        - Composition: Centered, low angle shot
        - High detail

        Follow FLUX structure: Subject + Action + Style + Context
        """
    )

    results['test_4'] = run_test(
        orchestrator,
        "Multiple Variations",
        """
        Generate 2 variations of a futuristic AI robot assistant.

        Style: Photorealistic CGI rendering
        Setting: Clean white studio environment
        Lighting: Professional three-point lighting
        Details: Chrome and matte black materials, LED accents
        Composition: Full body shot, centered
        Mood: Friendly and approachable

        Square HD format, 2 images.
        """
    )

    results['test_5'] = run_test(
        orchestrator,
        "Complex Geometric Abstract",
        """
        Create a minimalist geometric abstract composition.

        Colors (exact hex):
        - Primary: #FF6B6B (coral red)
        - Secondary: #4ECDC4 (turquoise)
        - Accent: #FFE66D (yellow)

        Style: Flat design, clean edges
        Composition: Overlapping circles and triangles
        Background: Pure white #FFFFFF
        Mood: Modern and vibrant

        Square HD.
        """
    )

    print("\n" + "=" * 80)
    print("TEST SUMMARY")
    print("=" * 80)

    passed = sum(1 for v in results.values() if v)
    total = len(results)

    for test_name, status in results.items():
        print(f"{test_name}: {'✓ PASSED' if status else '✗ FAILED'}")

    print("\n" + "-" * 80)
    print(f"Total: {passed}/{total} tests passed")
    print("=" * 80)

    if passed == total:
        print("\n🎉 ALL TESTS PASSED! AETERNUS orchestration working perfectly.")
    else:
        print(f"\n⚠️  {total - passed} test(s) failed.")


if __name__ == "__main__":
    main()
