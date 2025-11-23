"""
Comprehensive verification of SAM3 installation and video
"""
import torch
from sam3.model_builder import build_sam3_image_model
from sam3.model.sam3_image_processor import Sam3Processor
from PIL import Image
import cv2
import numpy as np
import os

print("=" * 70)
print("STEP 1: Verify SAM3 Model Installation")
print("=" * 70)

# Check PyTorch and GPU
print(f"PyTorch version: {torch.__version__}")
print(f"CUDA available: {torch.cuda.is_available()}")
print(f"GPU: {torch.cuda.get_device_name(0)}")
print(f"VRAM: {torch.cuda.get_device_properties(0).total_memory / 1e9:.2f} GB")

# Load model
print("\nLoading SAM3 image model...")
try:
    model = build_sam3_image_model()
    processor = Sam3Processor(model)
    print(f"✓ Model loaded successfully")
    print(f"  Device: {next(model.parameters()).device}")
    print(f"  Dtype: {next(model.parameters()).dtype}")
except Exception as e:
    print(f"✗ Model loading failed: {e}")
    exit(1)

print("\n" + "=" * 70)
print("STEP 2: Test Model with Demo Image")
print("=" * 70)

# Create a simple test image with a blue rectangle (simulating a blue car)
test_img = np.zeros((480, 640, 3), dtype=np.uint8)
test_img[:] = (200, 200, 200)  # Gray background
# Draw a blue rectangle
test_img[150:350, 200:440] = (0, 0, 255)  # Blue rectangle (BGR)
test_img_rgb = cv2.cvtColor(test_img, cv2.COLOR_BGR2RGB)
pil_test = Image.fromarray(test_img_rgb)

print("Created synthetic test image with blue rectangle")
inference_state = processor.set_image(pil_test)

prompts = ["blue rectangle", "blue", "rectangle", "blue object", "object"]
for prompt in prompts:
    output = processor.set_text_prompt(state=inference_state, prompt=prompt)
    num_found = len(output["masks"])
    if num_found > 0:
        print(f"✓ Detected with prompt '{prompt}': {num_found} objects, scores: {output['scores'].tolist()}")
    else:
        print(f"✗ No detection with prompt '{prompt}'")

print("\n" + "=" * 70)
print("STEP 3: Verify Video File")
print("=" * 70)

video_path = "/workspace/ytvideo.mp4"
if not os.path.exists(video_path):
    print(f"✗ Video not found at {video_path}")
    exit(1)

file_size = os.path.getsize(video_path) / (1024 * 1024)  # MB
print(f"✓ Video file exists: {video_path}")
print(f"  File size: {file_size:.2f} MB")

cap = cv2.VideoCapture(video_path)
if not cap.isOpened():
    print("✗ Cannot open video file")
    exit(1)

total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
fps = cap.get(cv2.CAP_PROP_FPS)
width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
codec = int(cap.get(cv2.CAP_PROP_FOURCC))

print(f"✓ Video properties:")
print(f"  Resolution: {width}x{height}")
print(f"  Total frames: {total_frames}")
print(f"  FPS: {fps}")
print(f"  Codec: {codec}")

print("\n" + "=" * 70)
print("STEP 4: Extract Sample Frames and Analyze Content")
print("=" * 70)

sample_frames = [0, total_frames // 4, total_frames // 2, 3 * total_frames // 4]

for idx in sample_frames:
    cap.set(cv2.CAP_PROP_POS_FRAMES, idx)
    ret, frame = cap.read()

    if not ret:
        print(f"✗ Cannot read frame {idx}")
        continue

    # Analyze frame content
    frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

    # Check color distribution
    mean_r = frame_rgb[:,:,0].mean()
    mean_g = frame_rgb[:,:,1].mean()
    mean_b = frame_rgb[:,:,2].mean()
    std_dev = frame_rgb.std()

    # Detect if frame has significant blue content
    blue_mask = (frame_rgb[:,:,2] > 100) & (frame_rgb[:,:,2] > frame_rgb[:,:,0]) & (frame_rgb[:,:,2] > frame_rgb[:,:,1])
    blue_percentage = (blue_mask.sum() / blue_mask.size) * 100

    print(f"\nFrame {idx}:")
    print(f"  RGB means: R={mean_r:.1f}, G={mean_g:.1f}, B={mean_b:.1f}")
    print(f"  Std dev: {std_dev:.1f}")
    print(f"  Blue content: {blue_percentage:.2f}%")

    if blue_percentage > 1:
        print(f"  → This frame HAS significant blue content!")

cap.release()

print("\n" + "=" * 70)
print("STEP 5: Test Model on Actual Video Frames")
print("=" * 70)

cap = cv2.VideoCapture(video_path)

# Test frames with significant blue content first
for idx in sample_frames:
    cap.set(cv2.CAP_PROP_POS_FRAMES, idx)
    ret, frame = cap.read()
    if not ret:
        continue

    frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    pil_frame = Image.fromarray(frame_rgb)

    print(f"\nTesting frame {idx}:")
    inference_state = processor.set_image(pil_frame)

    test_prompts = ["blue car", "car", "blue", "vehicle", "blue object", "object", "anything"]

    for prompt in test_prompts:
        output = processor.set_text_prompt(state=inference_state, prompt=prompt)
        num_found = len(output["masks"])

        if num_found > 0:
            print(f"  ✓ '{prompt}': {num_found} objects, scores: {output['scores'].tolist()[:3]}")
            break
    else:
        print(f"  ✗ No objects detected with any prompt")

cap.release()

print("\n" + "=" * 70)
print("DIAGNOSIS COMPLETE")
print("=" * 70)
