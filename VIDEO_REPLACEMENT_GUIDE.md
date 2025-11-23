# AETERNUS Video Object Replacement

Replace any object in a video with AI-generated photorealistic content.

## What It Does

AETERNUS combines three AI models to replace objects in videos:

```
Your Video → SAM3 Segmentation → FLUX.1 Generation → Video Compositor → New Video
```

### Example Workflow

**Input:** Video with a blue car
**Command:** "Replace the blue car with a red Ferrari"
**Output:** Video with a photorealistic red Ferrari in place of the blue car

## How It Works

### Step 1: Segmentation (SAM3)
```
Original Video → SAM3 detects "blue car" → Generates mask for all frames
```
SAM3 identifies and tracks the blue car across every frame of the video.

### Step 2: Generation (FLUX.1)
```
Reference Frame + Mask → FLUX.1 generates "red Ferrari, photorealistic" → New Object
```
FLUX.1 creates a photorealistic Ferrari that matches the size and perspective of the original car.

### Step 3: Compositing
```
Original Frame + Generated Ferrari + Mask → Blend → Final Frame
```
The Ferrari is seamlessly composited into each frame, preserving lighting and shadows.

## Usage Examples

### Example 1: Simple Replacement

```python
from aeternus_orchestrator import AETERNUSOrchestrator

orchestrator = AETERNUSOrchestrator(
    anthropic_api_key="your_key",
    fal_api_key="your_key",
    sam3_api_url="https://your-ngrok-url.app"
)

result = orchestrator.execute("""
    Replace the blue car in /path/to/video.mp4
    with a red Ferrari (photorealistic)
    Save to /path/to/output.mp4
""")
```

### Example 2: Creative Transformations

```python
# Replace car with futuristic vehicle
orchestrator.execute("""
    In video.mp4, replace the blue car with a
    futuristic cyberpunk hovercar with neon lights,
    photorealistic, 8k detail
""")

# Replace person's clothing
orchestrator.execute("""
    In fashion_video.mp4, replace the person's shirt
    with a leather jacket, photorealistic studio lighting
""")

# Replace background objects
orchestrator.execute("""
    In street_scene.mp4, replace all the buildings
    with futuristic glass skyscrapers
""")
```

### Example 3: Direct API

```python
from video_compositor import VideoCompositor

compositor = VideoCompositor(
    sam3_api_url="https://your-ngrok-url.app",
    fal_api_key="your_fal_key"
)

result = compositor.process_video_with_replacement(
    video_path="/path/to/input.mp4",
    output_path="/path/to/output.mp4",
    object_to_replace="blue car",
    replacement_prompt="red Ferrari sports car, photorealistic, studio lighting",
    reference_frame_index=50,  # Frame to use for generation
    blend_edges=True  # Smooth blending
)
```

## Real-World Use Cases

### 1. Product Visualization
**Before:** Product demo video with prototype
**After:** Same video with final production model

```python
orchestrator.execute("""
    Replace the prototype phone in demo.mp4
    with the final iPhone model, photorealistic
""")
```

### 2. Virtual Staging
**Before:** Empty room walkthrough
**After:** Furnished room with specific style

```python
orchestrator.execute("""
    In room_tour.mp4, add modern minimalist furniture:
    - Grey sectional sofa
    - Glass coffee table
    - Abstract wall art
    Make it photorealistic with natural lighting
""")
```

### 3. Content Localization
**Before:** Video with US-specific cars/brands
**After:** Same video with local equivalents

```python
orchestrator.execute("""
    Replace all Ford trucks in video.mp4
    with Toyota Hilux trucks for Australian market
""")
```

### 4. Historical Recreation
**Before:** Modern street scene
**After:** Same scene from the 1950s

```python
orchestrator.execute("""
    Replace all modern cars in street.mp4
    with 1950s classic cars, vintage film look
""")
```

### 5. Creative Video Effects
**Before:** Normal racing video
**After:** Sci-fi racing with hovercars

```python
orchestrator.execute("""
    Replace all race cars in race.mp4
    with futuristic hovercars, neon trails,
    cyberpunk aesthetic, photorealistic CGI quality
""")
```

## Technical Details

### Quality Settings

```python
compositor.process_video_with_replacement(
    video_path="input.mp4",
    output_path="output.mp4",
    object_to_replace="blue car",
    replacement_prompt="red Ferrari",

    # Quality parameters
    reference_frame_index=50,      # Which frame to generate from
    image_size="square_hd",        # FLUX.1 resolution
    blend_edges=True,              # Smooth edge blending
    edge_blur_radius=5             # Edge blur amount (pixels)
)
```

### Image Size Options

- `square_hd`: 1024x1024 (best quality)
- `square`: 512x512 (faster)
- `portrait_4_3`: 768x1024
- `landscape_4_3`: 1024x768
- `portrait_16_9`: 576x1024
- `landscape_16_9`: 1024x576

### Performance

**Example: 10-second video at 30fps**
- Segmentation: ~30 seconds (SAM3)
- Generation: ~10 seconds (FLUX.1)
- Compositing: ~60 seconds (300 frames)
- **Total:** ~2 minutes

**Costs (estimated):**
- Claude orchestration: $0.01
- SAM3: Free (Colab GPU)
- FLUX.1 generation: $0.05
- **Total:** ~$0.06 per video

### Requirements

**Minimum:**
- Input video (any format)
- Claude API key
- FAL.AI API key
- SAM3 running on Colab

**Recommended:**
- GPU for faster compositing (optional)
- High-quality source video
- Clear object boundaries

## Advanced Features

### Multiple Object Replacement

```python
# Replace multiple objects sequentially
orchestrator.execute("""
    In video.mp4:
    1. Replace blue car with red Ferrari
    2. Replace white car with black Porsche
    3. Save to cars_replaced.mp4
""")
```

### Style Transfer

```python
orchestrator.execute("""
    Replace the modern building in video.mp4
    with Victorian architecture, maintain same structure,
    photorealistic, period-accurate details
""")
```

### Context-Aware Replacement

```python
orchestrator.execute("""
    Analyze the video lighting and time of day.
    Replace the daytime sky in video.mp4 with
    a sunset sky that matches the lighting conditions.
""")
```

## Limitations

1. **Object Visibility:** Object must be clearly visible and distinguishable
2. **Occlusion:** Partially hidden objects may have artifacts
3. **Motion Blur:** Fast-moving objects may have edge issues
4. **Lighting Changes:** Large lighting changes between frames may cause inconsistency
5. **Camera Movement:** Extreme camera shake may affect tracking

## Tips for Best Results

1. **Choose Good Reference Frame:**
   - Pick frame where object is fully visible
   - Good lighting
   - Clear boundaries

2. **Write Specific Prompts:**
   - Include style: "photorealistic", "studio lighting"
   - Include details: "red Ferrari 488 GTB, glossy paint"
   - Include perspective: "side view", "front angle"

3. **Match Original Context:**
   - Consider lighting in original video
   - Match perspective and angle
   - Maintain realistic scale

4. **Use Edge Blending:**
   - Always enable `blend_edges=True`
   - Adjust `edge_blur_radius` if edges look harsh
   - Test different blur radii (3-10 pixels)

## Troubleshooting

### No Object Detected
```
Problem: SAM3 returns 0 objects
Solution:
- Try different text prompts ("car" instead of "blue car")
- Try different reference frames
- Check if object is clearly visible
```

### Poor Generation Quality
```
Problem: FLUX.1 generates low-quality replacement
Solution:
- Improve prompt with more details
- Use higher image_size setting
- Increase num_inference_steps (30-50)
- Add style keywords: "photorealistic", "8k", "studio lighting"
```

### Visible Edges/Seams
```
Problem: Replacement object has visible edges
Solution:
- Enable blend_edges=True
- Increase edge_blur_radius (try 7-10)
- Check mask quality from SAM3
```

### Flickering in Output Video
```
Problem: Replacement object flickers between frames
Solution:
- Use consistent reference frame
- Check SAM3 segmentation quality
- Ensure stable object tracking
```

## Next Steps

1. **Setup:** Follow [SETUP_GUIDE.md](SETUP_GUIDE.md) to install AETERNUS
2. **Quick Start:** Run `python replace_object_example.py`
3. **Experiment:** Try different prompts and settings
4. **Production:** Integrate into your video processing pipeline
