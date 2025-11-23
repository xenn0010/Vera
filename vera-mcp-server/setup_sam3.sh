#!/bin/bash
# Setup script for SAM 3

echo "Cloning SAM 3 repository..."
if [ ! -d "sam3" ]; then
    git clone https://github.com/facebookresearch/sam3.git
else
    echo "SAM 3 repo already exists."
fi

echo "Installing SAM 3..."
cd sam3
pip install -e .
cd ..

echo "Downloading SAM 3 Checkpoint..."
# Note: This is a placeholder URL. You need to get the actual URL from the repo or Meta.
mkdir -p models
if [ ! -f "models/sam3_large.pth" ]; then
    echo "Please download the SAM 3 checkpoint to models/sam3_large.pth"
    # wget https://dl.fbaipublicfiles.com/segment_anything_3/sam3_large.pth -O models/sam3_large.pth
fi

echo "Setup complete!"
