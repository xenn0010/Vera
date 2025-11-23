#!/bin/bash
# Download YouTube video locally and upload to droplet for segmentation

YOUTUBE_URL="$1"
TEXT_PROMPT="${2:-a person}"

if [ -z "$YOUTUBE_URL" ]; then
    echo "Usage: $0 <youtube_url> [text_prompt]"
    exit 1
fi

echo "Downloading video from YouTube..."
yt-dlp -f "best[ext=mp4]/best" -o "/tmp/video.mp4" "$YOUTUBE_URL"

if [ $? -ne 0 ]; then
    echo "ERROR: Failed to download video"
    exit 1
fi

echo "Uploading video to droplet..."
scp /tmp/video.mp4 root@134.199.203.91:/tmp/video.mp4

echo "Copying video into Docker container..."
ssh root@134.199.203.91 "docker cp /tmp/video.mp4 rocm:/workspace/video.mp4"

echo "Running segmentation on droplet..."
ssh root@134.199.203.91 "docker exec rocm python3 -c '
from sam3.model_builder import build_sam3_video_predictor
import matplotlib.pyplot as plt
import numpy as np

print(\"Loading SAM3 video predictor...\")
video_predictor = build_sam3_video_predictor()

video_path = \"/workspace/video.mp4\"
text_prompt = \"$TEXT_PROMPT\"

print(f\"Starting video session for: {video_path}\")
response = video_predictor.handle_request(
    request=dict(
        type=\"start_session\",
        resource_path=video_path,
    )
)
session_id = response[\"session_id\"]
print(f\"Session started: {session_id}\")

print(f\"Adding text prompt: {text_prompt}\")
response = video_predictor.handle_request(
    request=dict(
        type=\"add_prompt\",
        session_id=session_id,
        frame_index=0,
        text=text_prompt,
    )
)

output = response[\"outputs\"]
print(f\"Segmentation complete!\")
print(f\"Output keys: {list(output.keys())}\")

if \"masks\" in output:
    masks = output[\"masks\"]
    print(f\"Generated masks for {len(masks)} frames\")
'"

echo "Done!"
