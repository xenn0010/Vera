import os
import requests
from ..config import Config

class ProPainterWrapper:
    def __init__(self):
        """
        ProPainter wrapper for video inpainting via API.
        ProPainter runs on Colab A100 alongside SAM3.
        """
        print("Initializing ProPainter Wrapper...")
        self.api_url = os.getenv("PROPAINTER_API_URL", "")
        print(f"ProPainter API URL loaded: {self.api_url if self.api_url else 'NOT SET'}")

    def inpaint_video(self, video_path: str, mask_data: dict, output_path: str = None):
        """
        Remove object from video using ProPainter inpainting.

        Args:
            video_path: Path to input video
            mask_data: Mask information from SAM3 (dict with frame masks)
            output_path: Where to save inpainted video

        Returns:
            dict with status and inpainted video path
        """
        print(f"Inpainting video: {video_path}")

        if not self.api_url:
            print("ProPainter API not configured. Using mock response.")
            return {
                "success": False,
                "error": "ProPainter API URL not set. Deploy ProPainter on Colab first.",
                "inpainted_video": None
            }

        try:
            # Send video and masks to ProPainter API
            response = requests.post(
                f"{self.api_url}/inpaint_video",
                json={
                    "video_path": video_path,
                    "masks": mask_data,
                    "output_path": output_path
                },
                timeout=600  # 10 minutes for video processing
            )

            if response.status_code == 200:
                result = response.json()
                return {
                    "success": True,
                    "inpainted_video": result['inpainted_video_url'],
                    "message": f"Video inpainted successfully"
                }
            else:
                return {
                    "success": False,
                    "error": f"ProPainter API error: {response.status_code}",
                    "inpainted_video": None
                }

        except Exception as e:
            print(f"Error calling ProPainter: {e}")
            return {
                "success": False,
                "error": str(e),
                "inpainted_video": None
            }

    def remove_object(self, video_path: str, mask_data: dict):
        """
        Convenience method for object removal.
        Just inpaints without replacement.
        """
        return self.inpaint_video(video_path, mask_data)
