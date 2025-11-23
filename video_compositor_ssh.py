"""
Video Compositor - SSH to AMD MI300X for SAM3 segmentation
Uses existing SAM3 installation on 134.199.203.91 droplet
"""
import cv2
import numpy as np
from PIL import Image
import subprocess
import tempfile
import os
import fal_client
from typing import Dict, Any
import base64
import io


class VideoCompositorSSH:
    def __init__(
        self,
        sam3_ssh_host: str,
        sam3_docker_container: str,
        fal_api_key: str
    ):
        self.sam3_ssh_host = sam3_ssh_host
        self.sam3_docker_container = sam3_docker_container
        os.environ["FAL_KEY"] = fal_api_key

    def segment_object_ssh(
        self,
        video_path: str,
        text_prompt: str,
        frame_index: int = 0
    ) -> Dict[str, Any]:
        """Run SAM3 segmentation on AMD server via SSH"""

        video_name = os.path.basename(video_path)
        remote_video_path = f"/workspace/{video_name}"

        print(f"Uploading video to AMD server...")
        subprocess.run(
            f"scp {video_path} {self.sam3_ssh_host}:{remote_video_path}",
            shell=True,
            check=True
        )

        segment_script = f"""
import sys
sys.path.insert(0, '/workspace/sam3')

from sam3.model_builder import build_sam3_video_predictor
import cv2
import numpy as np
import pickle

video_predictor = build_sam3_video_predictor()

response = video_predictor.handle_request(
    request=dict(
        type="start_session",
        resource_path="{remote_video_path}",
    )
)
session_id = response["session_id"]

response = video_predictor.handle_request(
    request=dict(
        type="add_prompt",
        session_id=session_id,
        frame_index={frame_index},
        text="{text_prompt}",
    )
)

initial_output = response["outputs"]

if len(initial_output['out_obj_ids']) > 0:
    outputs_per_frame = {{}}
    for resp in video_predictor.handle_stream_request(
        request=dict(
            type="propagate_in_video",
            session_id=session_id,
        )
    ):
        frame_idx = resp["frame_index"]
        pred_masks = resp["outputs"]["pred_masks"]

        if len(pred_masks) > 0:
            mask = pred_masks[0].cpu().numpy()
            outputs_per_frame[frame_idx] = mask

    with open('/workspace/segment_results.pkl', 'wb') as f:
        pickle.dump({{
            'session_id': session_id,
            'objects_found': len(initial_output['out_obj_ids']),
            'masks': outputs_per_frame
        }}, f)

    video_predictor.handle_request(
        request=dict(
            type="close_session",
            session_id=session_id,
        )
    )

    print(f"SUCCESS: Found {{len(initial_output['out_obj_ids'])}} objects")
else:
    print("NO_OBJECTS_FOUND")
"""

        with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
            f.write(segment_script)
            temp_script = f.name

        try:
            print(f"Running SAM3 segmentation on AMD MI300X for '{text_prompt}'...")

            cmd = f"cat {temp_script} | ssh {self.sam3_ssh_host} 'docker exec -i {self.sam3_docker_container} python3'"

            result = subprocess.run(
                cmd,
                shell=True,
                capture_output=True,
                text=True
            )

            if "NO_OBJECTS_FOUND" in result.stdout:
                return {
                    'success': False,
                    'objects_found': 0,
                    'error': f"No objects found matching '{text_prompt}'"
                }

            if "SUCCESS" not in result.stdout:
                return {
                    'success': False,
                    'error': f"Segmentation failed: {result.stderr}"
                }

            print("Downloading segmentation masks...")
            subprocess.run(
                f"scp {self.sam3_ssh_host}:/workspace/segment_results.pkl /tmp/segment_results.pkl",
                shell=True,
                check=True
            )

            import pickle
            with open('/tmp/segment_results.pkl', 'rb') as f:
                results = pickle.load(f)

            return {
                'success': True,
                'objects_found': results['objects_found'],
                'masks': results['masks']
            }

        finally:
            os.remove(temp_script)

    def generate_replacement_flux(
        self,
        prompt: str,
        reference_frame: np.ndarray,
        mask: np.ndarray,
        image_size: str = "square_hd"
    ) -> Image.Image:
        """Generate replacement using FLUX.1"""

        masked_region = cv2.bitwise_and(
            reference_frame,
            reference_frame,
            mask=mask.astype(np.uint8)
        )

        pil_image = Image.fromarray(cv2.cvtColor(masked_region, cv2.COLOR_BGR2RGB))

        with tempfile.NamedTemporaryFile(suffix='.png', delete=False) as tmp:
            pil_image.save(tmp.name)
            tmp_path = tmp.name

        try:
            upload_url = f"file://{tmp_path}"

            result = fal_client.subscribe(
                "fal-ai/beta-image-232/edit",
                arguments={
                    "prompt": prompt,
                    "image_urls": [upload_url],
                    "guidance_scale": 3.5,
                    "num_inference_steps": 50,
                    "image_size": image_size,
                    "enable_safety_checker": True
                },
                with_logs=True
            )

            import requests
            image_url = result['images'][0]['url']
            img_response = requests.get(image_url)
            img_response.raise_for_status()

            return Image.open(io.BytesIO(img_response.content))

        finally:
            os.remove(tmp_path)

    def composite_frame(
        self,
        original_frame: np.ndarray,
        replacement_image: Image.Image,
        mask: np.ndarray,
        blend_edges: bool = True,
        edge_blur_radius: int = 5
    ) -> np.ndarray:
        """Composite replacement into frame"""

        replacement_np = cv2.cvtColor(
            np.array(replacement_image.resize(
                (original_frame.shape[1], original_frame.shape[0])
            )),
            cv2.COLOR_RGB2BGR
        )

        mask_3channel = cv2.cvtColor(
            mask.astype(np.uint8) * 255,
            cv2.COLOR_GRAY2BGR
        )

        if blend_edges:
            mask_3channel = cv2.GaussianBlur(
                mask_3channel,
                (edge_blur_radius*2+1, edge_blur_radius*2+1),
                0
            )

        mask_float = mask_3channel.astype(float) / 255.0

        composited = (
            replacement_np * mask_float +
            original_frame * (1 - mask_float)
        ).astype(np.uint8)

        return composited

    def process_video_with_replacement(
        self,
        video_path: str,
        output_path: str,
        object_to_replace: str,
        replacement_prompt: str,
        reference_frame_index: int = 0,
        image_size: str = "square_hd",
        blend_edges: bool = True
    ) -> Dict[str, Any]:
        """Complete workflow: segment → generate → composite"""

        print(f"\nStep 1: Segmenting '{object_to_replace}' using SAM3 on AMD MI300X...")

        segment_data = self.segment_object_ssh(
            video_path,
            object_to_replace,
            reference_frame_index
        )

        if not segment_data['success']:
            return segment_data

        print(f"Found {segment_data['objects_found']} object(s)")

        cap = cv2.VideoCapture(video_path)
        cap.set(cv2.CAP_PROP_POS_FRAMES, reference_frame_index)
        ret, reference_frame = cap.read()
        cap.release()

        if not ret:
            return {
                'success': False,
                'error': f"Could not read frame {reference_frame_index}"
            }

        reference_mask = segment_data['masks'][reference_frame_index]

        print(f"\nStep 2: Generating replacement with FLUX.1...")
        print(f"Prompt: '{replacement_prompt}'")

        replacement_image = self.generate_replacement_flux(
            replacement_prompt,
            reference_frame,
            reference_mask,
            image_size
        )

        print(f"\nStep 3: Compositing into all frames...")

        cap = cv2.VideoCapture(video_path)
        fps = cap.get(cv2.CAP_PROP_FPS)
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

        fourcc = cv2.VideoWriter_fourcc(*'mp4v')
        out = cv2.VideoWriter(output_path, fourcc, fps, (width, height))

        frame_num = 0
        while True:
            ret, frame = cap.read()
            if not ret:
                break

            if frame_num in segment_data['masks']:
                mask = segment_data['masks'][frame_num]
                composited = self.composite_frame(
                    frame,
                    replacement_image,
                    mask,
                    blend_edges=blend_edges
                )
                out.write(composited)
            else:
                out.write(frame)

            frame_num += 1
            if frame_num % 30 == 0:
                print(f"  Processed {frame_num}/{total_frames} frames...")

        cap.release()
        out.release()

        print(f"\nComplete! Output: {output_path}")
        print(f"Processed {frame_num} frames")

        return {
            'success': True,
            'output_path': output_path,
            'frames_processed': frame_num,
            'objects_found': segment_data['objects_found']
        }
