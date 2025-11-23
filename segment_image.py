"""
SAM3 Video Segmentation from YouTube
Downloads a YouTube video and segments objects using text prompts
"""

from sam3.model_builder import build_sam3_video_predictor
import matplotlib.pyplot as plt
import numpy as np
from PIL import Image
import os
import subprocess

# YouTube URL and output path
youtube_url = "https://www.youtube.com/shorts/DK7Ac82pLCA"  # CHANGE THIS
output_path = "/workspace/downloaded_video.mp4"
text_prompt = "the blue car"  # What to segment: "a car", "a dog", "a player in red", "trees"

# Download video from YouTube using yt-dlp
print(f"Downloading video from: {youtube_url}")
download_cmd = [
    "yt-dlp",
    "--extractor-args", "youtube:player_client=default",
    "-f", "bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best",
    "-o", output_path,
    youtube_url
]
result = subprocess.run(download_cmd, capture_output=True, text=True)
if result.returncode != 0:
    print(f"Download failed: {result.stderr}")
    print("Trying alternative method...")
    download_cmd = [
        "yt-dlp",
        "--extractor-args", "youtube:player_client=android",
        "-f", "best[ext=mp4]/best",
        "-o", output_path,
        youtube_url
    ]
    subprocess.run(download_cmd, check=True)
print(f"Video downloaded to: {output_path}")

# Load the video predictor
print("Loading SAM3 video predictor...")
video_predictor = build_sam3_video_predictor()
print("Video predictor loaded")

video_path = output_path

# Start a session
print(f"Starting video session for: {video_path}")
response = video_predictor.handle_request(
    request=dict(
        type="start_session",
        resource_path=video_path,
    )
)
session_id = response["session_id"]
print(f"Session started: {session_id}")

# Add text prompt on first frame (frame_index=0)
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
print(f"Output keys: {output.keys()}")

# Get masks for all frames
if "masks" in output:
    masks = output["masks"]
    print(f"Generated masks for {len(masks)} frames")

    # Visualize first few frames
    num_frames_to_show = min(5, len(masks))
    fig, axes = plt.subplots(1, num_frames_to_show, figsize=(20, 4))

    for i in range(num_frames_to_show):
        ax = axes[i] if num_frames_to_show > 1 else axes
        mask = masks[i]

        # Display mask
        ax.imshow(mask.cpu().numpy().squeeze(), cmap='viridis')
        ax.set_title(f"Frame {i}")
        ax.axis("off")

    plt.tight_layout()
    plt.show()

# Additional interactive refinement with points (optional)
# You can add point prompts to refine the segmentation
# response = video_predictor.handle_request(
#     request=dict(
#         type="add_prompt",
#         session_id=session_id,
#         frame_index=0,
#         point=[x, y],  # Add point coordinates
#         label=1,  # 1 for foreground, 0 for background
#     )
# )

print("Video segmentation complete!")
