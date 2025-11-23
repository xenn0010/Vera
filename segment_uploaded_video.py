from sam3.model_builder import build_sam3_video_predictor
import matplotlib.pyplot as plt
import numpy as np

video_path = "/workspace/ytvideo.mp4"
text_prompt = "the blue car"

print("Loading SAM3 video predictor...")
video_predictor = build_sam3_video_predictor()
print("Video predictor loaded")

print(f"Starting video session for: {video_path}")
response = video_predictor.handle_request(
    request=dict(
        type="start_session",
        resource_path=video_path,
    )
)
session_id = response["session_id"]
print(f"Session started: {session_id}")

print(f"Adding text prompt: {text_prompt}")
response = video_predictor.handle_request(
    request=dict(
        type="add_prompt",
        session_id=session_id,
        frame_index=0,
        text=text_prompt,
    )
)

output = response["outputs"]
print(f"Segmentation complete!")
print(f"Output keys: {list(output.keys())}")

if "masks" in output:
    masks = output["masks"]
    print(f"Generated masks for {len(masks)} frames")
    print(f"Mask shape: {masks[0].shape if len(masks) > 0 else 'N/A'}")
else:
    print("No masks in output")
    print(f"Full output: {output}")

print("Video segmentation complete!")
