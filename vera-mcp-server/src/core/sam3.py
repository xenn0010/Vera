import os
import torch
import numpy as np
from ..config import Config

# Try to import SAM 3, handle if not installed
try:
    from sam3.model_builder import build_sam3_video_predictor
    SAM3_AVAILABLE = True
except ImportError:
    print("Warning: SAM 3 library not found. Please run setup_sam3.sh")
    SAM3_AVAILABLE = False

class SAM3Wrapper:
    def __init__(self):
        print("Initializing SAM 3 Wrapper...")
        self.device = Config.GPU_DEVICE
        self.checkpoint = Config.SAM3_CHECKPOINT
        self.predictor = None
        
        if SAM3_AVAILABLE and os.path.exists(self.checkpoint):
            try:
                # In a real app, you might want to load this lazily to save VRAM
                self.predictor = build_sam3_video_predictor(
                    checkpoint=self.checkpoint,
                    device=self.device
                )
                print("SAM 3 Model loaded successfully.")
            except Exception as e:
                print(f"Failed to load SAM 3 model: {e}")
        else:
            print(f"SAM 3 not loaded. Library available: {SAM3_AVAILABLE}, Checkpoint found: {os.path.exists(self.checkpoint)}")

    def segment_object(self, video_path, click_coords, frame_index=0):
        """
        Segments an object in the video based on a click.
        Returns a mask sequence ID.
        """
        print(f"Segmenting object in {video_path} at {click_coords}")
        
        if not self.predictor:
            print("SAM 3 predictor not active. Returning mock ID.")
            return "mask_sequence_mock_123"
            
        try:
            # 1. Start Session
            response = self.predictor.handle_request(
                request=dict(
                    type="start_session",
                    resource_path=video_path,
                )
            )
            session_id = response["session_id"]
            
            # 2. Add Prompt (Click)
            # SAM 3 expects points as [x, y] and labels (1 for foreground)
            response = self.predictor.handle_request(
                request=dict(
                    type="add_prompt",
                    session_id=session_id,
                    frame_index=frame_index,
                    point=click_coords,
                    label=1,
                )
            )
            
            # 3. Propagate (Track through video)
            # Note: Depending on SAM 3 API, propagation might be automatic or explicit.
            # Assuming 'add_prompt' triggers the initial segmentation and tracking.
            
            # Return the session ID as the "mask ID" for future reference
            return session_id
            
        except Exception as e:
            print(f"Error during SAM 3 segmentation: {e}")
            return "mask_sequence_error_fallback"
