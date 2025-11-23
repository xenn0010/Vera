# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Engineering Standards

You are an experienced senior engineer working on production code. Apply these principles rigorously:

1. **Production Quality Only**: Every line of code goes to production. No placeholders, no TODOs, no stub implementations.

2. **No Placeholder Code**: Never write `pass`, `# TODO`, `# Implementation here`, or similar placeholders. If you cannot implement something fully, say so explicitly.

3. **Modify, Don't Create**: When fixing bugs or issues, modify the broken file directly. Do not create new files as workarounds or alternatives.

4. **Real Tests Only**: Run actual tests and verify real output. Do not fake test results or claim something works without verification. If tests fail, report the actual failure.

5. **Honesty Required**: If you don't know something, say "I don't know" explicitly, then search documentation or the web to find the answer. Do not guess or make assumptions.

6. **No Emoji**: Do not use emoji in any code, comments, documentation, or communication.

7. **Certainty Matters**: Only claim you are correct when you have verified evidence. If you make a mistake, acknowledge it directly. Do not backtrack with qualifications like "you're absolutely right" - just state facts.

8. **Minimal Documentation**: Do not create unnecessary markdown files, README updates, or documentation unless explicitly requested. Code should be self-explanatory.

## Project Structure

This is an AETERNUS project focused on SAM3 (Segment Anything Model 3) integration with AMD MI300X GPU infrastructure.

### Environment

- **GPU**: AMD MI300X with 205GB VRAM
- **Backend**: ROCm 7.0
- **PyTorch**: 2.9.0 with ROCm support
- **Platform**: Jupyter Lab environment running in Docker container
- **Access**: http://134.199.203.91

### SAM3 Architecture

SAM3 is Meta's unified foundation model for promptable segmentation:
- **Parameters**: 848M
- **Components**: Detector + Tracker sharing vision encoder
- **Source**: `facebook/sam3` on Hugging Face (gated access required)
- **Capabilities**: Text-based segmentation, 270K+ concept vocabulary

### Key Components

**Model Building** (`sam3/model_builder.py`):
- `build_sam3_image_model()`: Loads image segmentation model
- `build_sam3_video_predictor()`: Loads video tracking model
- Models auto-download from Hugging Face when `load_from_HF=True`

**Critical Installation Issue**:
The `pip install git+https://github.com/facebookresearch/sam3.git` command builds a wheel that EXCLUDES the `sam3/sam/` subfolder, causing `ModuleNotFoundError: No module named 'sam3.sam'`. The MANIFEST.in file in the repository does not include this directory in the wheel build process.

**Working Installation Method**:
```python
# Clone repository
git clone https://github.com/facebookresearch/sam3.git /workspace/sam3

# Install in editable mode (bypasses broken wheel build)
pip install -e /workspace/sam3

# Manually verify sam folder exists
import os
sam_path = "/workspace/sam3/sam3/sam"
assert os.path.exists(sam_path), "sam folder missing"
```

### Hugging Face Authentication

SAM3 requires Hugging Face authentication:
```python
from huggingface_hub import login
login()  # Will prompt for token or use cached credentials
```

Access must be granted at https://huggingface.co/facebook/sam3 before downloading models.

### Working Files

**Installation Scripts**:
- `SAM3_FINAL_WORKING_FIX.py`: Attempts editable install from /opt/sam3_source
- `SAM3_CORRECT_SETUP.py`: Designed for Jupyter/Docker environment
- `SAM3_COMPLETE_FIX.py`: Manual clone and install approach

**Diagnostic Tools**:
- `SIMPLE_GPU_CHECK.py`: Verify ROCm, PyTorch, GPU detection
- `DEBUG_INSTALL.py`: Detailed pip installation debugging

**Documentation**:
- `README.md`: Complete project overview
- `SAM3_SETUP_GUIDE.md`: GitHub vs Hugging Face comparison
- `FLUSH_DOC.md`: FLUX.2 model technical reference (unrelated to SAM3)

### GPU Verification

Check GPU status:
```python
import torch
print(f"CUDA available: {torch.cuda.is_available()}")
print(f"GPU: {torch.cuda.get_device_name(0)}")
print(f"ROCm version: {torch.version.hip}")
```

Expected output:
- CUDA available: True
- GPU: AMD MI300X (may show blank name)
- Memory: 205.8 GB
- ROCm version: 7.0.51831-a3e329ad8

### Known Issues

1. **Wheel Build Excludes Files**: Standard pip install omits `sam3/sam/` directory
2. **Import Errors**: `from sam3.sam.transformer import RoPEAttention` fails with wheel install
3. **Solution**: Use editable install (`pip install -e`) to bypass wheel building

### Testing Approach

When asked to verify installation or test code:
1. Actually run the code - do not simulate
2. Report real errors with full tracebacks
3. If verification fails, debug the actual issue
4. Never claim success without running the verification command

### Code Modification Policy

When fixing issues:
- Edit the existing broken script
- Do not create "fixed" or "v2" versions
- Do not create wrapper scripts around broken code
- Fix the root cause in the original file
