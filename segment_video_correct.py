from sam3.model_builder import build_sam3_video_predictor
import cv2

video_path = "/workspace/ytvideo.mp4"
text_prompt = "car"

print("Loading SAM3 video predictor...")
video_predictor = build_sam3_video_predictor()

print(f"Starting video session...")
response = video_predictor.handle_request(
    request=dict(
        type="start_session",
        resource_path=video_path,
    )
)
session_id = response["session_id"]
print(f"Session started: {session_id}")

print(f"Adding text prompt: '{text_prompt}' on frame 0")
response = video_predictor.handle_request(
    request=dict(
        type="add_prompt",
        session_id=session_id,
        frame_index=0,
        text=text_prompt,
    )
)

initial_output = response["outputs"]
print(f"Initial detection on frame 0:")
print(f"  Objects found: {len(initial_output['out_obj_ids'])}")
print(f"  Object IDs: {initial_output['out_obj_ids']}")
print(f"  Confidence scores: {initial_output['out_probs']}")

if len(initial_output['out_obj_ids']) > 0:
    print(f"\nPropagating masks across all video frames...")
    outputs_per_frame = {}
    for response in video_predictor.handle_stream_request(
        request=dict(
            type="propagate_in_video",
            session_id=session_id,
        )
    ):
        frame_idx = response["frame_index"]
        outputs_per_frame[frame_idx] = response["outputs"]
        if frame_idx % 50 == 0:
            print(f"  Processed frame {frame_idx}")

    print(f"\nSegmentation complete!")
    print(f"Total frames processed: {len(outputs_per_frame)}")
    print(f"Objects tracked: {len(initial_output['out_obj_ids'])}")
else:
    print("\nNo objects detected. Try different prompts:")
    print("  - 'vehicle', 'person', 'object'")
    print("  - Try a different frame_index (not just 0)")

print("\nClosing session...")
video_predictor.handle_request(
    request=dict(
        type="close_session",
        session_id=session_id,
    )
)
print("Done!")
