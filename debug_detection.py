"""
Debug why SAM3 video isn't detecting anything
Test multiple approaches to find what works
"""
from sam3.model_builder import build_sam3_video_predictor, build_sam3_image_model
from sam3.model.sam3_image_processor import Sam3Processor
from PIL import Image
import cv2
import torch

video_path = "/workspace/ytvideo.mp4"

print("=" * 60)
print("STEP 1: Extract and test frames as images")
print("=" * 60)

# Extract frames at different positions
cap = cv2.VideoCapture(video_path)
total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
print(f"Total frames in video: {total_frames}")

test_frames = [0, total_frames // 4, total_frames // 2, 3 * total_frames // 4]
print(f"Testing frames: {test_frames}")

# Test with IMAGE model first (like your successful screenshot)
print("\nLoading SAM3 IMAGE model...")
image_model = build_sam3_image_model()
processor = Sam3Processor(image_model)
print("Image model loaded")

test_prompts = ["car", "vehicle", "blue car", "toy car", "racing car", "object"]

for frame_idx in test_frames:
    cap.set(cv2.CAP_PROP_POS_FRAMES, frame_idx)
    ret, frame = cap.read()
    if not ret:
        continue

    # Convert to PIL Image
    frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    pil_image = Image.fromarray(frame_rgb)

    print(f"\n--- Testing frame {frame_idx} with IMAGE model ---")
    inference_state = processor.set_image(pil_image)

    for prompt in test_prompts:
        output = processor.set_text_prompt(state=inference_state, prompt=prompt)
        num_found = len(output["masks"])
        if num_found > 0:
            print(f"  ✓ '{prompt}': Found {num_found} objects!")
            print(f"    Scores: {output['scores']}")
            break
    else:
        print(f"  ✗ No objects found with any prompt")

cap.release()

print("\n" + "=" * 60)
print("STEP 2: Test VIDEO model with successful prompts")
print("=" * 60)

print("\nLoading SAM3 VIDEO predictor...")
video_predictor = build_sam3_video_predictor()

response = video_predictor.handle_request(
    request=dict(
        type="start_session",
        resource_path=video_path,
    )
)
session_id = response["session_id"]

# Test the same frames with video model
for frame_idx in test_frames:
    print(f"\n--- Testing frame {frame_idx} with VIDEO model ---")

    for prompt in test_prompts:
        response = video_predictor.handle_request(
            request=dict(
                type="add_prompt",
                session_id=session_id,
                frame_index=frame_idx,
                text=prompt,
            )
        )
        output = response["outputs"]
        num_found = len(output['out_obj_ids'])

        if num_found > 0:
            print(f"  ✓ '{prompt}': Found {num_found} objects!")
            print(f"    IDs: {output['out_obj_ids']}")
            print(f"    Scores: {output['out_probs']}")

            # This worked! Try propagating
            print(f"\n  Propagating across video...")
            frame_count = 0
            for resp in video_predictor.handle_stream_request(
                request=dict(
                    type="propagate_in_video",
                    session_id=session_id,
                )
            ):
                frame_count += 1
                if frame_count % 100 == 0:
                    print(f"    Processed {frame_count} frames...")

            print(f"  SUCCESS! Segmented {frame_count} frames")
            print(f"  Working prompt: '{prompt}' on frame {frame_idx}")
            break
        else:
            print(f"  ✗ '{prompt}': No objects")

    if num_found > 0:
        break

video_predictor.handle_request(
    request=dict(
        type="close_session",
        session_id=session_id,
    )
)

print("\n" + "=" * 60)
print("DONE")
print("=" * 60)
