"""Final comprehensive test with hardcoded keys"""
from aeternus_simple import AETERNUSSimple

import os
orchestrator = AETERNUSSimple(
    anthropic_api_key=os.getenv("ANTHROPIC_API_KEY"),
    fal_api_key=os.getenv("FAL_KEY")
)

print("╔" + "═" * 78 + "╗")
print("║" + " " * 20 + "AETERNUS FINAL COMPREHENSIVE TEST" + " " * 25 + "║")
print("╚" + "═" * 78 + "╝")
print("\nClaude Haiku 4.5 orchestrating FLUX.1 with prompting guidelines")
print("Endpoint: fal-ai/beta-image-232/edit\n")

tests = [
    ("Cyberpunk City", """
Generate a photorealistic image of a futuristic cyberpunk city at sunset.
Include neon lights, flying cars, and towering skyscrapers.
Square HD resolution.
    """),

    ("Product Photography", """
Create product photography:
Subject: Ceramic coffee mug with steam rising
Style: Ultra-realistic product photography
Lighting: Professional softbox lighting
Background: Concrete surface
Colors: #8B4513 brown, #F5DEB3 wheat
Camera: 50mm, f/2.8
Composition: Rule of thirds
Square HD.
    """),

    ("Ferrari with Hex Color", """
Red Ferrari sports car:
- Exact color: #FF2800 (Ferrari red)
- Studio lighting, dramatic shadows
- Black background
- 85mm lens, f/1.4
- Low angle, centered
- Photorealistic, high detail
Square HD.
    """),
]

results = {}
for name, task in tests:
    print(f"\n{'='*80}")
    print(f"TEST: {name}")
    print(f"{'='*80}")
    print(f"Task: {task.strip()}")
    print("\nExecuting...")

    try:
        result = orchestrator.execute(task)
        print(f"\n✓ SUCCESS")
        print(f"Result: {result[:200]}..." if len(result) > 200 else f"Result: {result}")
        results[name] = True
    except Exception as e:
        print(f"\n✗ FAILED: {e}")
        results[name] = False

print(f"\n{'='*80}")
print("FINAL SUMMARY")
print(f"{'='*80}")
passed = sum(1 for v in results.values() if v)
total = len(results)
for name, status in results.items():
    print(f"{name}: {'✓ PASSED' if status else '✗ FAILED'}")
print(f"\nTotal: {passed}/{total} tests passed")
print(f"{'='*80}")

if passed == total:
    print("\n🎉 ALL TESTS PASSED!")
    print("AETERNUS orchestration fully operational.")
    print("Claude Haiku 4.5 successfully orchestrating FLUX.1 with prompting guidelines.")
