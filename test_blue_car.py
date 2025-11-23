"""
Test "blue car" prompt thoroughly - the one that worked on screenshot
"""
from sam3.model_builder import build_sam3_image_model
from sam3.model.sam3_image_processor import Sam3Processor
from PIL import Image
import cv2
import torch

video_path = "/workspace/ytvideo.mp4"

print("Loading SAM3 IMAGE model...")
image_model = build_sam3_image_model()
processor = Sam3Processor(image_model)
print(f"Model device: {next(image_model.parameters()).device}")

# Extract every 10th frame and test
cap = cv2.VideoCapture(video_path)
total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
print(f"Total frames: {total_frames}")

test_frames = list(range(0, total_frames, 10))  # Every 10th frame
print(f"Testing {len(test_frames)} frames")

prompts_to_test = [
    "blue car",
    "a blue car",
    "the blue car",
    "car",
    "blue",
]

found_anything = False

for frame_idx in test_frames:
    cap.set(cv2.CAP_PROP_POS_FRAMES, frame_idx)
    ret, frame = cap.read()
    if not ret:
        continue

    frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    pil_image = Image.fromarray(frame_rgb)

    inference_state = processor.set_image(pil_image)

    for prompt in prompts_to_test:
        try:
            output = processor.set_text_prompt(state=inference_state, prompt=prompt)
            num_found = len(output["masks"])

            if num_found > 0:
                print(f"\n✓ FOUND! Frame {frame_idx}, prompt '{prompt}'")
                print(f"  Objects: {num_found}")
                print(f"  Scores: {output['scores'].tolist()}")
                print(f"  Boxes: {output['boxes'].tolist()}")
                found_anything = True
                break
        except Exception as e:
            print(f"Error on frame {frame_idx}, prompt '{prompt}': {e}")

    if found_anything:
        break

    if frame_idx % 50 == 0:
        print(f"  Tested frame {frame_idx}... no detections yet")

cap.release()

if not found_anything:
    print("\n✗ No objects detected in any frame with any prompt variation")
    print("\nPossible issues:")
    print("1. The screenshot you tested might be from a DIFFERENT video")
    print("2. The video file downloaded might be corrupted or different")
    print("3. There might be a model configuration issue")
    print("\nPlease verify:")
    print("- Is /home/yab/Downloads/ytvideo.mp4 the same video as the screenshot?")
    print("- Can you share the screenshot file path you successfully tested?")
