"""
Video Compositor - Replace segmented objects with AI-generated content
Combines SAM3 segmentation + FLUX.1 generation + compositing
"""
import cv2
import numpy as np
from PIL import Image
import requests
import fal_client
from typing import Dict, Any, List
import base64
import io


class VideoCompositor:
    def __init__(self, sam3_api_url: str, fal_api_key: str):
        self.sam3_api_url = sam3_api_url
        import os
        os.environ["FAL_KEY"] = fal_api_key

    def segment_object_from_video(
        self,
        video_path: str,
        text_prompt: str,
        frame_index: int = 0
    ) -> Dict[str, Any]:
        """Segment object from video using SAM3"""
        with open(video_path, 'rb') as f:
            files = {'file': f}
            response = requests.post(
                f"{self.sam3_api_url}/upload_video",
                files=files
            )
            response.raise_for_status()
            session_info = response.json()

        session_id = session_info['session_id']

        data = {
            'session_id': session_id,
            'text_prompt': text_prompt,
            'frame_index': frame_index
        }
        response = requests.post(
            f"{self.sam3_api_url}/segment_video",
            data=data
        )
        response.raise_for_status()
        segment_result = response.json()

        return {
            'session_id': session_id,
            'session_info': session_info,
            'segment_result': segment_result
        }

    def generate_replacement_image(
        self,
        prompt: str,
        reference_frame: np.ndarray,
        mask: np.ndarray,
        image_size: str = "square_hd"
    ) -> Image.Image:
        """Generate replacement object using FLUX.1"""
        masked_region = cv2.bitwise_and(reference_frame, reference_frame, mask=mask.astype(np.uint8))

        pil_image = Image.fromarray(cv2.cvtColor(masked_region, cv2.COLOR_BGR2RGB))

        buffer = io.BytesIO()
        pil_image.save(buffer, format='PNG')
        buffer.seek(0)

        import tempfile
        with tempfile.NamedTemporaryFile(suffix='.png', delete=False) as tmp:
            tmp.write(buffer.read())
            tmp_path = tmp.name

        from pathlib import Path
        import time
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

        import os
        os.remove(tmp_path)

        image_url = result['images'][0]['url']
        img_response = requests.get(image_url)
        img_response.raise_for_status()

        return Image.open(io.BytesIO(img_response.content))

    def composite_frame(
        self,
        original_frame: np.ndarray,
        replacement_image: Image.Image,
        mask: np.ndarray,
        blend_edges: bool = True,
        edge_blur_radius: int = 5
    ) -> np.ndarray:
        """Composite replacement image into original frame using mask"""
        replacement_np = cv2.cvtColor(
            np.array(replacement_image.resize((original_frame.shape[1], original_frame.shape[0]))),
            cv2.COLOR_RGB2BGR
        )

        mask_3channel = cv2.cvtColor(mask.astype(np.uint8) * 255, cv2.COLOR_GRAY2BGR)

        if blend_edges:
            mask_3channel = cv2.GaussianBlur(mask_3channel, (edge_blur_radius*2+1, edge_blur_radius*2+1), 0)

        mask_float = mask_3channel.astype(float) / 255.0

        composited = (replacement_np * mask_float + original_frame * (1 - mask_float)).astype(np.uint8)

        return composited

    def process_video_with_replacement(
        self,
        video_path: str,
        output_path: str,
        object_to_replace: str,
        replacement_prompt: str,
        reference_frame_index: int = 0,
        image_size: str = "square_hd",
        blend_edges: bool = True,
        progress_callback=None
    ) -> Dict[str, Any]:
        """
        Complete workflow: segment object, generate replacement, composite into all frames

        Args:
            video_path: Input video path
            output_path: Output video path
            object_to_replace: Text prompt for object to segment (e.g., "blue car")
            replacement_prompt: FLUX.1 prompt for replacement (e.g., "red sports car, photorealistic")
            reference_frame_index: Frame to use for generating replacement
            image_size: FLUX.1 image size
            blend_edges: Blend mask edges for smoother compositing
            progress_callback: Function(frame_num, total_frames, message)
        """
        print(f"Step 1: Segmenting '{object_to_replace}' from video...")
        segment_data = self.segment_object_from_video(
            video_path,
            object_to_replace,
            reference_frame_index
        )

        if segment_data['segment_result']['objects_found'] == 0:
            return {
                'success': False,
                'error': f"No objects found matching '{object_to_replace}'"
            }

        print(f"Found {segment_data['segment_result']['objects_found']} object(s)")

        cap = cv2.VideoCapture(video_path)
        cap.set(cv2.CAP_PROP_POS_FRAMES, reference_frame_index)
        ret, reference_frame = cap.read()
        cap.release()

        if not ret:
            return {
                'success': False,
                'error': f"Could not read frame {reference_frame_index}"
            }

        session_id = segment_data['session_id']
        response = requests.post(
            f"{self.sam3_api_url}/get_frame_mask",
            data={
                'session_id': session_id,
                'frame_index': reference_frame_index,
                'object_index': 0
            }
        )

        if response.status_code == 404:
            print("Note: get_frame_mask endpoint not available, using basic mask")
            mask = np.ones((reference_frame.shape[0], reference_frame.shape[1]), dtype=np.uint8)
        else:
            response.raise_for_status()
            mask_data = response.json()
            mask_b64 = mask_data['mask']
            mask_bytes = base64.b64decode(mask_b64)
            mask_image = Image.open(io.BytesIO(mask_bytes))
            mask = np.array(mask_image) > 0

        print(f"\nStep 2: Generating replacement with FLUX.1...")
        print(f"Prompt: '{replacement_prompt}'")

        replacement_image = self.generate_replacement_image(
            replacement_prompt,
            reference_frame,
            mask,
            image_size
        )

        print(f"\nStep 3: Compositing replacement into all frames...")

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

            composited = self.composite_frame(
                frame,
                replacement_image,
                mask,
                blend_edges=blend_edges
            )

            out.write(composited)

            frame_num += 1
            if progress_callback:
                progress_callback(frame_num, total_frames, f"Compositing frame {frame_num}/{total_frames}")
            elif frame_num % 30 == 0:
                print(f"  Processed {frame_num}/{total_frames} frames...")

        cap.release()
        out.release()

        requests.post(
            f"{self.sam3_api_url}/close_session",
            data={'session_id': session_id}
        )

        print(f"\nComplete! Output saved to: {output_path}")
        print(f"Processed {frame_num} frames")

        return {
            'success': True,
            'output_path': output_path,
            'frames_processed': frame_num,
            'objects_found': segment_data['segment_result']['objects_found']
        }


if __name__ == "__main__":
    import os
    from dotenv import load_dotenv

    load_dotenv()

    compositor = VideoCompositor(
        sam3_api_url=os.getenv("SAM3_API_URL"),
        fal_api_key=os.getenv("FAL_KEY")
    )

    result = compositor.process_video_with_replacement(
        video_path="/home/yab/Downloads/ytvideo.mp4",
        output_path="/home/yab/Downloads/output_video.mp4",
        object_to_replace="blue car",
        replacement_prompt="red Ferrari sports car, photorealistic, studio lighting, high detail",
        reference_frame_index=50,
        blend_edges=True
    )

    print(f"\nResult: {result}")
