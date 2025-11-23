from sam3.model_builder import build_sam3_video_predictor

video_path = "/workspace/ytvideo.mp4"
text_prompt = "car"

print("Loading SAM3 video predictor...")
video_predictor = build_sam3_video_predictor()

print(f"Starting video session for: {video_path}")
response = video_predictor.handle_request(
    request=dict(
        type="start_session",
        resource_path=video_path,
    )
)
session_id = response["session_id"]
print(f"Session started: {session_id}")

print(f"Adding text prompt: '{text_prompt}'")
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
print(f"Objects found: {len(output['out_obj_ids'])}")
print(f"Object IDs: {output['out_obj_ids']}")
print(f"Confidence scores: {output['out_probs']}")
print(f"Bounding boxes: {output['out_boxes_xywh']}")
print(f"Num tracked: {output['frame_stats']['num_obj_tracked']}")
