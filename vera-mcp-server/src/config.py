import os

class Config:
    SAM3_CHECKPOINT = os.getenv("SAM3_CHECKPOINT", "/models/sam3_large.pth")
    NEMOTRON_ENDPOINT = os.getenv("NEMOTRON_ENDPOINT", "https://integrate.api.nvidia.com/v1")
    NEMOTRON_API_KEY = os.getenv("NEMOTRON_API_KEY", "")
    FAL_KEY = os.getenv("FAL_KEY", "")
    GPU_DEVICE = os.getenv("GPU_DEVICE", "cuda:0")
    PROPAINTER_API_URL = os.getenv("PROPAINTER_API_URL", "")

    # Paths
    WORKSPACE_DIR = os.getenv("WORKSPACE_DIR", "/home/yab/AETERNUS/workspace")
    PROPAINTER_PATH = os.getenv("PROPAINTER_PATH", "/home/yab/AETERNUS/ProPainter")
