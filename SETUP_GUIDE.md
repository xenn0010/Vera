# AETERNUS Setup Guide

Complete setup guide for the AETERNUS AI orchestration system with Claude, SAM3, FLUX.1, and Nemotron.

## Architecture

```
AETERNUS Orchestrator (Claude Sonnet 4.5)
├── SAM3 (Video/Image Segmentation) - Google Colab + ngrok
├── FLUX.1 (Image Generation/Editing) - FAL.AI API
└── Nemotron VL (Vision-Language Analysis) - Local/Docker
```

## Prerequisites

1. Python 3.10+
2. API Keys:
   - Anthropic API key (https://console.anthropic.com/)
   - FAL.AI API key (https://fal.ai/dashboard/keys)
   - NVIDIA NGC API key (optional, for Nemotron)
3. Google Colab account (for SAM3)
4. ngrok account (https://dashboard.ngrok.com/)

## Installation

### 1. Install Python Dependencies

```bash
cd /home/yab/AETERNUS
pip install -r requirements.txt
```

### 2. Configure Environment Variables

```bash
cp .env.example .env
```

Edit `.env` and add your API keys:

```bash
# Required
ANTHROPIC_API_KEY=sk-ant-xxxxx
FAL_KEY=xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx

# Optional (if using SAM3)
SAM3_API_URL=https://xxxx.ngrok-free.app

# Optional (if using Nemotron)
NEMOTRON_API_KEY=nvapi-xxxxxxxxxxx
NEMOTRON_API_URL=http://0.0.0.0:8000
```

### 3. Setup SAM3 (Optional)

SAM3 provides text-based video and image segmentation.

**Start SAM3 Server on Google Colab:**

1. Upload `SAM3_FINAL_WORKING.ipynb` to Google Colab
2. Enable GPU runtime: Runtime > Change runtime type > GPU
3. Run all cells in order
4. When prompted, enter:
   - HuggingFace token (get from https://huggingface.co/settings/tokens)
   - ngrok authtoken (get from https://dashboard.ngrok.com/get-started/your-authtoken)
5. Copy the public URL (e.g., `https://xxxx.ngrok-free.app`)
6. Add to `.env`: `SAM3_API_URL=https://xxxx.ngrok-free.app`

**Connect from Local Machine:**

```bash
python connect_to_colab_api.py
```

### 4. Setup Nemotron (Optional)

Nemotron provides vision-language analysis using NVIDIA's VL model.

**Using Docker:**

```bash
# Login to NVIDIA Container Registry
docker login nvcr.io
Username: $oauthtoken
Password: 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

# Pull and run Nemotron container
docker pull nvcr.io/nvidia/nemotron-nano-12b-v2-vl:latest
docker run -d -p 8000:8000 --gpus all nvcr.io/nvidia/nemotron-nano-12b-v2-vl:latest
```

**Test Nemotron:**

```bash
curl -X 'POST' \
  'http://0.0.0.0:8000/v1/chat/completions' \
  -H 'Accept: application/json' \
  -H 'Content-Type: application/json' \
  -d '{
    "model": "nvidia/nemotron-nano-12b-v2-vl",
    "messages": [
      {
        "role": "user",
        "content": [
          {
            "type": "text",
            "text": "What is in this image?"
          },
          {
            "type": "image_url",
            "image_url": {
              "url": "https://upload.wikimedia.org/wikipedia/commons/thumb/d/dd/Gfp-wisconsin-madison-the-nature-boardwalk.jpg/2560px-Gfp-wisconsin-madison-the-nature-boardwalk.jpg"
            }
          }
        ]
      }
    ],
    "max_tokens": 1024
  }'
```

## Usage

### Basic Usage

```python
from aeternus_orchestrator import AETERNUSOrchestrator
import os
from dotenv import load_dotenv

load_dotenv()

orchestrator = AETERNUSOrchestrator(
    anthropic_api_key=os.getenv("ANTHROPIC_API_KEY"),
    fal_api_key=os.getenv("FAL_KEY"),
    sam3_api_url=os.getenv("SAM3_API_URL"),  # Optional
    nemotron_api_key=os.getenv("NEMOTRON_API_KEY")  # Optional
)

result = orchestrator.execute("Generate an image of a futuristic city")
print(result)
```

### Example Workflows

Run example workflows:

```bash
python example_usage.py
```

Examples include:
1. Video segmentation with SAM3
2. Image generation with FLUX.1
3. Image analysis with Nemotron
4. Complex multi-model workflows
5. Image editing with FLUX.1

### Available Tools

Claude orchestrator has access to:

**SAM3 Tools:**
- `sam3_upload_video` - Upload video for segmentation
- `sam3_segment_video` - Segment video with text prompt
- `sam3_segment_image` - Segment image with text prompt
- `sam3_close_session` - Close video session

**FLUX.1 Tools:**
- `flux_generate_image` - Generate or edit images

**Nemotron Tools:**
- `nemotron_vision` - Analyze images with vision-language model

## Example Tasks

### 1. Segment Blue Car from Video

```python
task = """
I have a video at /home/yab/Downloads/ytvideo.mp4 with a blue car.
Segment the blue car and tell me how many frames it appears in.
"""
result = orchestrator.execute(task)
```

### 2. Generate Cyberpunk City

```python
task = """
Generate a photorealistic image of a cyberpunk city at sunset
with neon lights, flying cars, and towering skyscrapers.
Square HD resolution.
"""
result = orchestrator.execute(task)
```

### 3. Analyze and Regenerate

```python
task = """
1. Analyze this image: https://example.com/image.jpg
2. Generate a new artistic version in watercolor style
3. Explain what you created
"""
result = orchestrator.execute(task)
```

## Troubleshooting

### SAM3 Installation Issues

If SAM3 installation fails on Colab:
- Check Python version (requires 3.10+)
- Verify PyTorch 2.7.0 with CUDA 12.6 is installed
- Ensure editable install completed: `pip install -e /content/sam3`

### FAL.AI API Errors

If FLUX.1 fails:
- Verify `FAL_KEY` is set correctly in `.env`
- Check API quota at https://fal.ai/dashboard
- Ensure fal-client is installed: `pip install fal-client`

### Nemotron Connection Issues

If Nemotron fails:
- Check Docker container is running: `docker ps`
- Verify port 8000 is accessible
- Test with curl command from setup section

## Architecture Details

### Claude as Orchestrator

Claude Sonnet 4.5 acts as the central orchestrator:
- Analyzes user requests
- Plans execution sequence
- Coordinates multiple AI models
- Synthesizes results into coherent responses

### LangChain Integration

Uses LangChain for:
- Tool calling interface
- Agent execution framework
- Structured prompt templates
- Multi-step reasoning

### MCP Server Pattern

Each AI service is wrapped as an MCP-compatible tool:
- SAM3: Video/image segmentation server (Colab + ngrok)
- FLUX.1: Image generation API (FAL.AI)
- Nemotron: Vision-language server (Docker)

## Security Notes

1. Never commit `.env` file to version control
2. Rotate API keys regularly
3. Use ngrok with authentication for production
4. Limit SAM3 session lifetime
5. Monitor API usage and costs

## References

- SAM3: https://github.com/facebookresearch/sam3
- FLUX.1: https://fal.ai/models/fal-ai/beta-image-232
- Nemotron: https://catalog.ngc.nvidia.com/orgs/nvidia/teams/nemotron
- LangChain: https://python.langchain.com/
- Anthropic Claude: https://docs.anthropic.com/
