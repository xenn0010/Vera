from sam3.model_builder import build_sam3_video_predictor

video_path = "/workspace/ytvideo.mp4"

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

# Try multiple prompts on different frames
prompts = ["car", "vehicle", "person", "object", "toy car", "racing car"]
frames = [0, 10, 50, 100]

for frame_idx in frames:
    for prompt in prompts:
        print(f"\n--- Testing frame {frame_idx}, prompt: '{prompt}' ---")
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
        print(f"  Found {num_found} objects")
        if num_found > 0:
            print(f"  IDs: {output['out_obj_ids']}")
            print(f"  Scores: {output['out_probs']}")
            break
    if num_found > 0:
        break

print(f"\nBest result: {num_found} objects with prompt '{prompt}' on frame {frame_idx}")
