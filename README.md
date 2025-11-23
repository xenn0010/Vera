# AETERNUS - SAM3 on AMD MI300X

This project sets up Meta's SAM3 (Segment Anything Model 3) on an AMD MI300X GPU server for advanced image and video segmentation.

## System Overview

**GPU Server Specs:**
- **GPU**: AMD MI300X
- **VRAM**: 205.8 GB
- **Backend**: ROCm 7.0
- **PyTorch**: 2.9.0 with ROCm support
- **Compute**: 9.4, 304 multiprocessors

**Access:**
- Jupyter Lab: http://134.199.203.91
- SSH: `ssh root@134.199.203.91`

## Quick Start

### 1. Check Your GPU

Copy [SIMPLE_GPU_CHECK.py](SIMPLE_GPU_CHECK.py) into Jupyter notebook to verify GPU is working:
- Shows GPU name, memory, ROCm version
- Performance benchmark
- Confirms PyTorch CUDA/ROCm support

### 2. Install SAM3

**RECOMMENDED**: Use [SAM3_FINAL_INSTALL.py](SAM3_FINAL_INSTALL.py)

This script:
- ✓ Installs SAM3 from GitHub
- ✓ Authenticates with Hugging Face (required)
- ✓ Downloads 848M parameter model (~800MB)
- ✓ Loads model onto AMD MI300X GPU
- ✓ Creates helper functions for segmentation

**Prerequisites:**
1. Access to `facebook/sam3` on Hugging Face (you already have this ✓)
2. Hugging Face token (get at: https://huggingface.co/settings/tokens)

### 3. Use SAM3

Once installed, segment anything:

```python
# Single object
segment('photo.jpg', 'person')
segment('street.jpg', 'red car')
segment('room.jpg', 'laptop on desk')

# Multiple objects
segment_multiple('kitchen.jpg', ['knife', 'cutting board', 'tomato'])
```

## Project Files

### Installation & Setup
| File | Purpose |
|------|---------|
| [SAM3_FINAL_INSTALL.py](SAM3_FINAL_INSTALL.py) | **Main installation script** - Use this! |
| [SIMPLE_GPU_CHECK.py](SIMPLE_GPU_CHECK.py) | Verify GPU and PyTorch setup |
| [check_gpu_info.ipynb](check_gpu_info.ipynb) | Detailed GPU info notebook |
| [SAM3_SETUP_GUIDE.md](SAM3_SETUP_GUIDE.md) | Complete setup documentation |

### Alternative Scripts (for reference)
| File | Purpose |
|------|---------|
| [INSTALL_SAM3_ON_MI300X.py](INSTALL_SAM3_ON_MI300X.py) | Earlier version with access instructions |
| [PASTE_INTO_JUPYTER.py](PASTE_INTO_JUPYTER.py) | Simplified installation cell |
| [sam3_gpu_setup.py](sam3_gpu_setup.py) | Alternative setup approach |

### Documentation
| File | Description |
|------|-------------|
| [FLUSH_DOC.md](FLUSH_DOC.md) | FLUX.2 model technical guide |
| [INSTALL_SAM3.md](INSTALL_SAM3.md) | SAM3 installation notes |

## SAM3 Features

### Capabilities
- **Text-based segmentation**: Describe any object, SAM3 will find and segment it
- **270,000+ concepts**: Massive open-vocabulary understanding
- **Image & Video**: Works on both static images and video tracking
- **Multi-modal prompts**: Text, points, boxes, or mask prompts

### Model Details
- **Architecture**: 848M parameters
- **Components**: Unified detector + tracker sharing vision encoder
- **Source**: `facebook/sam3` on Hugging Face
- **Paper**: https://github.com/facebookresearch/sam3

### Example Use Cases
- Object detection and segmentation in photos
- Video object tracking
- Instance segmentation with natural language
- Multi-object scene understanding
- Fine-grained concept segmentation

## Technical Details

### Installation Process

1. **Install SAM3 package** from GitHub
   ```bash
   pip install git+https://github.com/facebookresearch/sam3.git
   ```

2. **Authenticate with Hugging Face**
   ```python
   from huggingface_hub import login
   login()
   ```

3. **Load model** (auto-downloads from HF)
   ```python
   from sam3.model_builder import build_sam3_image_model
   model = build_sam3_image_model(device='cuda', load_from_HF=True)
   ```

### Model Architecture

```
SAM3 (848M params)
├── Vision Encoder (shared)
│   └── ViT-based backbone
├── Detector
│   └── DETR-based, conditioned on text/geometry/exemplars
└── Tracker
    └── Transformer encoder-decoder (SAM 2 architecture)
```

### GPU Optimization

The AMD MI300X with 205GB VRAM can easily handle:
- Multiple simultaneous model instances
- Large batch processing
- Video segmentation on long sequences
- Multiple concurrent users

## Workflow

```
1. Upload/access image → 2. Call segment() → 3. Get masks → 4. Visualize results
                ↓
        Text prompt: "red car"
                ↓
        SAM3 processes on MI300X
                ↓
        Returns segmentation masks
                ↓
        Display side-by-side visualization
```

## Next Steps

### For Development
- [ ] Try different prompts and images
- [ ] Test video segmentation with `build_sam3_video_predictor()`
- [ ] Experiment with point/box prompts
- [ ] Build custom applications on top of SAM3

### For Production
- [ ] Set up batch processing pipeline
- [ ] Create API endpoints for segmentation
- [ ] Optimize inference speed with compilation
- [ ] Add result caching

## Resources

- **SAM3 GitHub**: https://github.com/facebookresearch/sam3
- **Hugging Face Model**: https://huggingface.co/facebook/sam3
- **Your GPU Server**: http://134.199.203.91
- **Jupyter Token**: See MOTD on server

## Support & Troubleshooting

### Common Issues

**"No module named 'sam3'"**
- Run the installation script first

**"Access denied from Hugging Face"**
- Request access at https://huggingface.co/facebook/sam3
- Run `huggingface-cli login`

**"CUDA out of memory"**
- Unlikely with 205GB VRAM, but reduce batch size if needed

**GPU not detected**
- Run `SIMPLE_GPU_CHECK.py` to diagnose
- Check if PyTorch was built with ROCm support

## Status

✅ GPU Server Connected
✅ ROCm 7.0 Verified
✅ PyTorch 2.9 Installed
✅ AMD MI300X Detected (205GB VRAM)
✅ Hugging Face Access Granted
✅ SAM3 Installation Scripts Ready

**Ready to segment anything!** 🎯

---

*Last updated: 2025-11-23*
*System: AMD MI300X | ROCm 7.0 | PyTorch 2.9*
