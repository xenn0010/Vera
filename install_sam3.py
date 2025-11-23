"""
SAM3 Installation and Test for AMD MI300X / ROCm Environment
Paste this entire cell into Jupyter Notebook and run it
"""

import subprocess
import sys
import os
from pathlib import Path

# Determine installation directory
install_dirs = ["/workspace/sam3", "/opt/sam3", str(Path.home() / "sam3")]
install_path = None

for dir_path in install_dirs:
    parent = str(Path(dir_path).parent)
    if os.path.exists(parent) and os.access(parent, os.W_OK):
        install_path = dir_path
        break

if not install_path:
    raise RuntimeError("No writable directory found for installation")

print(f"Installing SAM3 to: {install_path}")

# Clone repository
if os.path.exists(install_path):
    print(f"Removing existing directory: {install_path}")
    subprocess.run(f"rm -rf {install_path}", shell=True, check=True)

print("Cloning SAM3 repository...")
subprocess.run(f"git clone https://github.com/facebookresearch/sam3.git {install_path}", shell=True, check=True)

# Verify sam/ subfolder exists
sam_subfolder = Path(install_path) / "sam3" / "sam"
if not sam_subfolder.exists():
    raise RuntimeError(f"sam/ subfolder not found at {sam_subfolder}")

print(f"Verified sam/ subfolder exists: {sam_subfolder}")

# Install in editable mode
print("Installing SAM3 in editable mode...")
subprocess.run(f"pip install -e {install_path}", shell=True, check=True)

# Verify installation
print("\nVerifying installation...")
from sam3.sam import MaskDecoder, PromptEncoder, TwoWayTransformer
print("SUCCESS: sam3.sam module imported (MaskDecoder, PromptEncoder, TwoWayTransformer)")

# Check HuggingFace authentication
from huggingface_hub import HfFolder
token = HfFolder.get_token()
if token:
    print("HuggingFace: Authenticated")
else:
    print("HuggingFace: Not authenticated - run !huggingface-cli login")

print("\n=== SAM3 Installation Complete ===")
print(f"Installation path: {install_path}")
print("sam3.sam module verified")
print("\nTest model loading:")

# Test model loading
from sam3.model_builder import build_sam3_image_model
print("Loading SAM3 model from HuggingFace...")
model = build_sam3_image_model()
print(f"Model loaded successfully: {type(model)}")
print(f"Model device: {next(model.parameters()).device}")
print(f"Model dtype: {next(model.parameters()).dtype}")
