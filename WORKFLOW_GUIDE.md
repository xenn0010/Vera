# AETERNUS Physics-Aware Video Object Replacement

Complete workflow for replacing objects in video while preserving lighting, shadows, and physics.

## Architecture

```
Video → SAM3 (A100) → Object Masks
                ↓
Video → Gemini → Physics Analysis (lighting/shadows/reflections)
                ↓
        Claude Orchestrator
                ↓
  FLUX.1 → Generated Image (physics-aware)
                ↓
    Video Compositor → Final Video
```

## Setup

### 1. Google Colab A100 Setup (SAM3)

1. Open [SAM3_A100_API.ipynb](SAM3_A100_API.ipynb) in Google Colab
2. Runtime → Change runtime type → A100 GPU
3. Run all cells
4. Enter your Hugging Face token when prompted
5. Enter your ngrok auth token (get from https://dashboard.ngrok.com/get-started/your-authtoken)
6. Copy the public URL (e.g., `https://xxxx.ngrok-free.app`)
7. Add to `.env`:
   ```
   SAM3_API_URL=https://xxxx.ngrok-free.app
   ```

### 2. Local Environment

```bash
# Already set up if you've been following along
source venv/bin/activate
python aeternus_simple.py
```

## Workflow

### Example: Replace red car with blue sports car

```python
from aeternus_simple import AETERNUSSimple
from video_object_replacer import VideoObjectReplacer
import os
from dotenv import load_dotenv

load_dotenv()

# Initialize orchestrator
orchestrator = AETERNUSSimple(
    anthropic_api_key=os.getenv("ANTHROPIC_API_KEY"),
    fal_api_key=os.getenv("FAL_KEY"),
    gemini_api_key=os.getenv("GEMINI_API_KEY"),
    sam3_api_url=os.getenv("SAM3_API_URL")
)

# Step 1-3: Claude orchestrates SAM3 + Gemini + FLUX
task = """
Replace the red car in video.mp4 with a blue Lamborghini Huracan #0066FF.
Preserve all lighting, shadows, and reflections from the original scene.
"""

result = orchestrator.execute(task)
print(result)

# This will:
# 1. Call SAM3 to segment the red car
# 2. Call Gemini to analyze scene physics:
#    - Lighting direction and intensity
#    - Shadow angles and softness
#    - Surface reflections
#    - Camera perspective
# 3. Generate physics-aware FLUX prompt
# 4. Call FLUX to generate the blue Lamborghini
# 5. Return the generated image URL

# Step 4: Composite back into video
# (You'll need to extract the image URL and masks from the result)
```

### What Claude Does Automatically

When you give Claude the task, it will:

1. **Segment with SAM3:**
   ```python
   sam3_segment_object(
       video_path="/path/to/video.mp4",
       prompt="red car"
   )
   ```

2. **Analyze Physics with Gemini:**
   ```python
   gemini_analyze_video(
       video_path="/path/to/video.mp4",
       prompt="Analyze lighting: direction, intensity, color temperature.
               Describe shadows: angle, sharpness, opacity.
               Identify reflections on car surface and surrounding environment.
               Describe camera angle and perspective."
   )
   ```

3. **Generate with FLUX:**
   ```python
   flux_generate_image(
       prompt="blue Lamborghini Huracan #0066FF, metallic paint,
               daylight from upper left at 60 degrees creating sharp shadows
               at 45-degree angle, bright specular highlights on hood and roof,
               subtle blue sky reflection in windows, photographed at eye level
               with 50mm lens, ultra-realistic automotive photography on
               concrete surface"
   )
   ```

4. **Report:**
   - Generated image URL
   - Physics analysis summary
   - SAM3 masks data

## Physics Preservation

### Lighting Analysis (Gemini)

Gemini analyzes:
- **Direction**: "upper left at 60 degrees"
- **Intensity**: "bright daylight"
- **Color Temperature**: "5500K neutral"
- **Quality**: "hard shadows, direct sun"

### FLUX Prompt Generation (Claude)

Claude converts Gemini's analysis into FLUX prompt:
```
blue Lamborghini #0066FF, metallic paint with clear coat,
bright daylight from upper left creating sharp shadows at 45 degrees,
specular highlights on curved surfaces,
subtle environmental reflections,
photographed at eye level with 50mm lens f/2.8,
ultra-realistic automotive photography,
concrete surface with ambient occlusion
```

### Video Compositing (Python)

```python
replacer = VideoObjectReplacer()

result = replacer.replace_object_in_video(
    video_path="input.mp4",
    output_path="output.mp4",
    sam3_masks=masks_from_sam3,
    generated_image_url=flux_image_url,
    blend_mode="seamless"  # or "feathered" or "direct"
)
```

## Blend Modes

- **seamless**: Poisson blending for best quality (default)
- **feathered**: Gaussian blur at edges for soft transition
- **direct**: Alpha blending (fastest, visible edges)

## API Endpoints

### SAM3 (Colab A100)
```
POST {SAM3_API_URL}/segment_video
{
    "video_path": "/path/to/video.mp4",
    "prompt": "red car",
    "frames": [0, 10, 20]  // optional
}
```

### Gemini (Google Cloud)
- Handled automatically by aeternus_simple.py
- Uploads video, analyzes physics

### FLUX (FAL.AI)
- Handled automatically by aeternus_simple.py
- Endpoint: fal-ai/beta-image-232

## Example Results

**Input:**
- Video: car driving on street
- Task: Replace red car with blue Lamborghini

**SAM3 Output:**
- Pixel-perfect masks for red car across all frames
- Bounding boxes with object tracking

**Gemini Analysis:**
```
Lighting: Bright daylight from upper left (approximately 60-degree angle)
creating hard shadows. Color temperature approximately 5500K (neutral daylight).

Shadows: Sharp, well-defined shadows falling to lower right at 45-degree angle.
Shadow opacity approximately 70%, indicating direct sunlight with minimal diffusion.

Reflections: Metallic car surface shows specular highlights on hood and roof.
Windshield reflects blue sky. Chrome details show environmental reflections.

Camera: Eye-level perspective, approximately 50mm equivalent focal length,
shallow depth of field with background slightly blurred.
```

**FLUX Generation:**
- Blue Lamborghini with matching lighting
- Correct shadow angle and sharpness
- Appropriate specular highlights
- Matching camera perspective

**Final Output:**
- Video with seamlessly composited blue Lamborghini
- Physics-accurate lighting and shadows
- Consistent across all frames

## Troubleshooting

### SAM3 API not connecting
- Check ngrok tunnel is still active in Colab
- Verify SAM3_API_URL in .env matches ngrok URL
- Test with: `curl {SAM3_API_URL}/health`

### Gemini video upload failing
- Ensure video file < 2GB
- Check video format (MP4, WebM, MOV supported)
- Verify GEMINI_API_KEY is valid

### FLUX generation doesn't match physics
- Check Gemini's analysis includes all required details
- Verify Claude is using physics-aware prompt structure
- Review Claude's reasoning in the output

### Compositing looks unnatural
- Try different blend modes
- Check SAM3 masks are accurate
- Verify generated image resolution matches frame

## Cost Estimates

- **SAM3**: Free (A100 on Colab, 6 hours/day limit)
- **Gemini**: Free tier (25 requests/day)
- **FLUX**: ~$0.05 per image
- **Claude Haiku**: ~$0.25 per 1M tokens

Typical video replacement: **~$0.10 - $0.50** depending on length

## Next Steps

1. Run SAM3_A100_API.ipynb on Colab
2. Test with a sample video
3. Iterate on physics prompting
4. Add more blend modes if needed
