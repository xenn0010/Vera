"""
AETERNUS Video Object Replacer
Composites generated images back into video using SAM3 masks
"""
import cv2
import numpy as np
from PIL import Image
import requests
from io import BytesIO


class VideoObjectReplacer:
    def __init__(self):
        """Initialize Video Object Replacer"""

    def replace_object_in_video(
        self,
        video_path: str,
        output_path: str,
        sam3_masks: dict,
        generated_image_url: str,
        blend_mode: str = "seamless"
    ) -> dict:
        """
        Replace object in video with generated image

        Args:
            video_path: Input video file
            output_path: Output video file
            sam3_masks: SAM3 segmentation masks {frame_0: [[mask]], frame_10: [[mask]]}
            generated_image_url: URL of FLUX-generated replacement image
            blend_mode: "seamless" | "direct" | "feathered"

        Returns:
            dict with success status and details
        """
        try:
            # Download generated image
            response = requests.get(generated_image_url)
            generated_img = Image.open(BytesIO(response.content)).convert("RGBA")
            generated_np = np.array(generated_img)

            # Open video
            cap = cv2.VideoCapture(video_path)
            fps = cap.get(cv2.CAP_PROP_FPS)
            width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
            height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
            total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))

            # Setup video writer
            fourcc = cv2.VideoWriter_fourcc(*'mp4v')
            out = cv2.VideoWriter(output_path, fourcc, fps, (width, height))

            frame_idx = 0
            processed_frames = 0

            while cap.isOpened():
                ret, frame = cap.read()
                if not ret:
                    break

                frame_key = f"frame_{frame_idx}"

                # If this frame has a mask, composite the generated image
                if frame_key in sam3_masks:
                    masks = np.array(sam3_masks[frame_key])

                    if len(masks) > 0:
                        # Use first mask (primary object)
                        mask = masks[0]
                        mask_img = (mask * 255).astype(np.uint8)

                        # Resize generated image to fit bounding box
                        y_coords, x_coords = np.where(mask > 0)
                        if len(y_coords) > 0 and len(x_coords) > 0:
                            y_min, y_max = y_coords.min(), y_coords.max()
                            x_min, x_max = x_coords.min(), x_coords.max()

                            # Resize generated image to bbox size
                            bbox_width = x_max - x_min
                            bbox_height = y_max - y_min
                            gen_resized = cv2.resize(
                                generated_np,
                                (bbox_width, bbox_height),
                                interpolation=cv2.INTER_LANCZOS4
                            )

                            # Extract mask ROI
                            mask_roi = mask[y_min:y_max, x_min:x_max]

                            # Apply blending
                            if blend_mode == "seamless":
                                frame = self._seamless_blend(
                                    frame, gen_resized, mask_roi,
                                    x_min, y_min
                                )
                            elif blend_mode == "feathered":
                                frame = self._feathered_blend(
                                    frame, gen_resized, mask_roi,
                                    x_min, y_min
                                )
                            else:  # direct
                                frame = self._direct_blend(
                                    frame, gen_resized, mask_roi,
                                    x_min, y_min
                                )

                            processed_frames += 1

                out.write(frame)
                frame_idx += 1

            cap.release()
            out.release()

            return {
                "success": True,
                "output_path": output_path,
                "total_frames": total_frames,
                "processed_frames": processed_frames,
                "message": f"Replaced object in {processed_frames}/{total_frames} frames"
            }

        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }

    def _direct_blend(self, frame, generated, mask, x_offset, y_offset):
        """Direct alpha blending"""
        h, w = mask.shape
        frame_roi = frame[y_offset:y_offset+h, x_offset:x_offset+w]

        # Convert generated image to BGR
        gen_bgr = cv2.cvtColor(generated, cv2.COLOR_RGBA2BGR)

        # Expand mask to 3 channels
        mask_3ch = np.stack([mask]*3, axis=-1)

        # Blend
        blended = (gen_bgr * mask_3ch + frame_roi * (1 - mask_3ch)).astype(np.uint8)
        frame[y_offset:y_offset+h, x_offset:x_offset+w] = blended

        return frame

    def _feathered_blend(self, frame, generated, mask, x_offset, y_offset):
        """Feathered edge blending"""
        h, w = mask.shape

        # Apply Gaussian blur to mask for soft edges
        mask_blurred = cv2.GaussianBlur(mask, (21, 21), 11)

        frame_roi = frame[y_offset:y_offset+h, x_offset:x_offset+w]
        gen_bgr = cv2.cvtColor(generated, cv2.COLOR_RGBA2BGR)

        mask_3ch = np.stack([mask_blurred]*3, axis=-1)
        blended = (gen_bgr * mask_3ch + frame_roi * (1 - mask_3ch)).astype(np.uint8)
        frame[y_offset:y_offset+h, x_offset:x_offset+w] = blended

        return frame

    def _seamless_blend(self, frame, generated, mask, x_offset, y_offset):
        """Seamless cloning (Poisson blending)"""
        h, w = mask.shape

        # Center point for seamless clone
        center_x = x_offset + w // 2
        center_y = y_offset + h // 2

        gen_bgr = cv2.cvtColor(generated, cv2.COLOR_RGBA2BGR)
        mask_uint8 = (mask * 255).astype(np.uint8)

        try:
            # Use seamlessClone for best quality
            output = cv2.seamlessClone(
                gen_bgr,
                frame,
                mask_uint8,
                (center_x, center_y),
                cv2.NORMAL_CLONE
            )
            return output
        except:
            # Fallback to feathered blend if seamless fails
            return self._feathered_blend(frame, generated, mask, x_offset, y_offset)


if __name__ == "__main__":
    replacer = VideoObjectReplacer()
    print("Video Object Replacer initialized")
    print("Use this class to composite generated images back into video")
