# AETERNUS Project Inventory

Complete overview of all models, implementations, and capabilities.

## Core Orchestration

### 1. AETERNUS Orchestrator
**Files:**
- `aeternus_simple.py` - ✓ WORKING - Claude Haiku 4.5 orchestrating FLUX.1
- `aeternus_orchestrator.py` - LangChain version (has import issues, use simple version)

**Status:** ✓ FULLY OPERATIONAL
**Model:** Claude Haiku 4.5 (`claude-haiku-4-5-20251001`)
**Capabilities:**
- Orchestrates FLUX.1 image generation
- Applies FLUX prompting guidelines from FLUSH_DOC.md
- Supports hex color precision
- Structured JSON prompts
- Tool calling with Anthropic native API

**Test Results:**
- ✓ Cyberpunk city generation
- ✓ Product photography with hex colors
- ✓ Ferrari with precise color (#FF2800)
- ✓ Images downloaded and saved locally

**Usage:**
```python
from aeternus_simple import AETERNUSSimple
orchestrator = AETERNUSSimple(anthropic_api_key, fal_api_key)
result = orchestrator.execute("Generate a red Ferrari")
```

---

## AI Models Integrated

### 2. FLUX.1 (Image Generation)
**Endpoint:** `fal-ai/beta-image-232` and `fal-ai/beta-image-232/edit`
**Status:** ✓ FULLY OPERATIONAL
**Files:**
- `FLUSH_DOC.md` - Complete prompting guidelines
- `flux_ai.md` - API documentation
- `generate_and_save.py` - Working example with download

**Capabilities:**
- Text-to-image generation
- Image-to-image editing (up to 6 reference images)
- Hex color control (#FF0000)
- Typography rendering
- Multi-language support
- Structured JSON prompts
- NO negative prompts

**Prompting Structure:**
```
Subject + Action + Style + Context
```

**Test Results:**
- ✓ Generated cyberpunk city (1.90 MB PNG)
- ✓ Hex color precision working
- ✓ Square HD format (1024x1024)
- ✓ Images hosted on FAL CDN

---

### 3. SAM3 (Segment Anything Model 3)
**Status:** ⚠️ CONFIGURED (ROCm compatibility issues on AMD MI300X)
**Server:** AMD MI300X @ 134.199.203.91
**Model Size:** 848M parameters
**Files:**
- `install_sam3.py` - Installation script
- `SAM3_FINAL_WORKING.ipynb` - Colab setup (recommended)
- `SAM3_API_Server.ipynb` - FastAPI server setup
- `SAM3_Colab_Setup.ipynb` - Colab notebook
- `connect_to_colab_api.py` - Client connector

**Capabilities:**
- Text-based video/image segmentation
- 270,000+ concept vocabulary
- Video object tracking
- Multi-modal prompts (text, points, boxes)

**Known Issues:**
- Text encoder numerical overflow on AMD/ROCm
- Works correctly on NVIDIA GPUs (Colab recommended)
- Detected zero objects on AMD MI300X with ROCm 7.0

**Recommended Setup:**
- Google Colab with NVIDIA GPU (T4/A100)
- Use `SAM3_FINAL_WORKING.ipynb`
- Expose via ngrok tunnel
- Connect with `connect_to_colab_api.py`

**AMD Server Details:**
- GPU: AMD MI300X (205.8 GB VRAM)
- ROCm: 7.0
- PyTorch: 2.9.0
- Access: http://134.199.203.91
- SSH: root@134.199.203.91

---

### 4. Nemotron (Vision-Language Model)
**Status:** ✓ CONFIGURED (API key available)
**Model:** NVIDIA Nemotron nano 12B v2 VL
**Endpoint:** `http://0.0.0.0:8000` or `http://134.199.203.91:8000`
**Files:**
- `nemotron.md` - API documentation and credentials

**Capabilities:**
- Image analysis with natural language
- Vision-language understanding
- Supports image URLs

**API Key:**
```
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
```

**Expiration:** 05/23/2026

**Usage:**
```bash
curl -X POST http://0.0.0.0:8000/v1/chat/completions \
  -H 'Content-Type: application/json' \
  -d '{
    "model": "nvidia/nemotron-nano-12b-v2-vl",
    "messages": [{
      "role": "user",
      "content": [
        {"type": "text", "text": "What is in this image?"},
        {"type": "image_url", "image_url": {"url": "https://..."}}
      ]
    }],
    "max_tokens": 1024
  }'
```

**Status:** Not yet tested in orchestrator

---

## Video Compositing

### 5. Video Object Replacement
**Files:**
- `video_compositor.py` - SAM3 + FLUX.1 compositing engine
- `video_compositor_ssh.py` - SSH-based version for AMD server
- `VIDEO_REPLACEMENT_GUIDE.md` - Complete guide
- `replace_object_example.py` - Usage examples

**Status:** ⚠️ READY (pending SAM3 fix)

**Workflow:**
1. SAM3 segments object from video (e.g., "blue car")
2. FLUX.1 generates replacement (e.g., "red Ferrari")
3. Compositor blends replacement into all frames

**Example:**
```python
compositor.process_video_with_replacement(
    video_path="/path/to/video.mp4",
    output_path="/path/to/output.mp4",
    object_to_replace="blue car",
    replacement_prompt="red Ferrari, photorealistic, studio lighting"
)
```

**Features:**
- Edge blending
- Mask propagation across frames
- Reference frame selection
- Multiple object replacement

**Blocked by:** SAM3 ROCm compatibility issues

---

## Test Scripts

### Working Tests
- ✓ `test_final.py` - Comprehensive FLUX.1 test (3/3 passed)
- ✓ `test_quick.py` - Quick orchestration test
- ✓ `test_with_urls.py` - Shows image URLs
- ✓ `generate_and_save.py` - Generates and downloads images

### SAM3 Tests (on AMD server)
- `segment_image.py` - Basic segmentation
- `test_blue_car.py` - Blue car detection
- `comprehensive_verify.py` - Full diagnostic
- `check_checkpoint_loading.py` - Model loading verification

**Test Results:** All SAM3 tests detected 0 objects (ROCm issue)

---

## Documentation

### Guides
- `README.md` - SAM3 on AMD MI300X overview
- `SETUP_GUIDE.md` - Complete AETERNUS setup
- `VIDEO_REPLACEMENT_GUIDE.md` - Video compositing guide
- `CLAUDE.md` - Engineering standards

### Technical Docs
- `FLUSH_DOC.md` - FLUX.2 prompting principles
- `flux_ai.md` - FLUX API schema
- `nemotron.md` - Nemotron credentials
- `Steps.md` - Project steps

---

## Infrastructure

### AMD MI300X Server
**Address:** 134.199.203.91
**Access:**
- Jupyter: http://134.199.203.91
- SSH: root@134.199.203.91
- Docker: `rocm` container

**Specs:**
- GPU: AMD MI300X
- VRAM: 205.8 GB
- ROCm: 7.0
- PyTorch: 2.9.0
- Compute: 9.4, 304 multiprocessors

**Status:** ✓ Connected, SAM3 installed but text detection has issues

### Google Colab (Recommended for SAM3)
**Setup:** `SAM3_FINAL_WORKING.ipynb`
**GPU:** NVIDIA T4/A100
**Tunnel:** ngrok
**Status:** Ready to deploy

---

## Environment Configuration

**File:** `.env`

**API Keys:**
- ✓ ANTHROPIC_API_KEY - Claude Haiku 4.5
- ✓ FAL_KEY - FLUX.1 image generation
- ✓ NEMOTRON_API_KEY - Vision analysis
- SAM3_API_URL - (pending Colab deployment)

**All keys configured and tested**

---

## Current Capabilities

### ✓ Working Right Now
1. **Image Generation**
   - Claude Haiku 4.5 orchestrating FLUX.1
   - Hex color precision
   - Structured prompts
   - Download and save images

2. **Infrastructure**
   - AMD MI300X server connected
   - API keys configured
   - Nemotron endpoint ready

### ⚠️ Ready to Deploy
1. **SAM3 on Colab**
   - Notebook ready
   - Just needs deployment and ngrok tunnel

2. **Video Compositing**
   - Code complete
   - Waiting for SAM3 deployment

3. **Nemotron Integration**
   - API configured
   - Not yet added to orchestrator

### ❌ Blocked
1. **SAM3 on AMD/ROCm**
   - Text encoder overflow on AMD MI300X
   - Works on NVIDIA only
   - Use Colab instead

---

## Next Steps

### Immediate (Can Do Now)
1. ✓ FLUX.1 image generation - WORKING
2. Deploy SAM3 to Google Colab
3. Add Nemotron to orchestrator
4. Test video compositing workflow

### Future Enhancements
1. Add more FLUX.1 features (infographics, UI mockups)
2. Implement SAM3 video tracking
3. Create multi-model workflows
4. Build web interface

---

## Usage Examples

### Generate Image
```python
from aeternus_simple import AETERNUSSimple
orchestrator = AETERNUSSimple(api_key, fal_key)
result = orchestrator.execute("Generate a cyberpunk city at sunset")
```

### Replace Object in Video (when SAM3 deployed)
```python
from video_compositor import VideoCompositor
compositor = VideoCompositor(sam3_url, fal_key)
compositor.process_video_with_replacement(
    video_path="input.mp4",
    output_path="output.mp4",
    object_to_replace="blue car",
    replacement_prompt="red Ferrari, photorealistic"
)
```

### Analyze Image with Nemotron
```bash
curl -X POST http://134.199.203.91:8000/v1/chat/completions \
  -H 'Content-Type: application/json' \
  -d '{"model": "nvidia/nemotron-nano-12b-v2-vl", ...}'
```

---

**Last Updated:** 2025-11-23
**Status:** FLUX.1 orchestration fully operational, SAM3 ready for Colab deployment
