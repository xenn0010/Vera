"""
Client script to connect to SAM3 API running on Google Colab via ngrok tunnel
"""
import requests
import json
from pathlib import Path

class SAM3Client:
    def __init__(self, api_url):
        self.api_url = api_url.rstrip('/')
        self.session_id = None

    def health_check(self):
        response = requests.get(f"{self.api_url}/health")
        response.raise_for_status()
        return response.json()

    def upload_video(self, video_path):
        with open(video_path, 'rb') as f:
            files = {'file': f}
            response = requests.post(f"{self.api_url}/upload_video", files=files)
            response.raise_for_status()
            result = response.json()
            self.session_id = result['session_id']
            return result

    def segment_video(self, text_prompt, frame_index=0):
        if not self.session_id:
            raise ValueError("No active session. Upload a video first.")

        data = {
            'session_id': self.session_id,
            'text_prompt': text_prompt,
            'frame_index': frame_index
        }
        response = requests.post(f"{self.api_url}/segment_video", data=data)
        response.raise_for_status()
        return response.json()

    def segment_image(self, image_path, text_prompt):
        with open(image_path, 'rb') as f:
            files = {'file': f}
            data = {'text_prompt': text_prompt}
            response = requests.post(f"{self.api_url}/segment_image", files=files, data=data)
            response.raise_for_status()
            return response.json()

    def close_session(self):
        if not self.session_id:
            return

        data = {'session_id': self.session_id}
        response = requests.post(f"{self.api_url}/close_session", data=data)
        response.raise_for_status()
        self.session_id = None
        return response.json()


if __name__ == "__main__":
    ngrok_url = input("Enter ngrok URL from Colab (e.g., https://xxxx-xx-xxx-xxx-xxx.ngrok-free.app): ").strip()

    client = SAM3Client(ngrok_url)

    print("\n" + "="*70)
    print("Testing connection...")
    print("="*70)

    try:
        health = client.health_check()
        print(f"Status: {health['status']}")
        print(f"GPU: {health['gpu_name']}")
        print(f"GPU Available: {health['gpu_available']}")
        print(f"Active Sessions: {health['active_sessions']}")
    except Exception as e:
        print(f"Connection failed: {e}")
        exit(1)

    print("\n" + "="*70)
    print("Connected successfully!")
    print("="*70)

    video_path = "/home/yab/Downloads/ytvideo.mp4"

    if Path(video_path).exists():
        print(f"\nUploading video: {video_path}")

        try:
            upload_result = client.upload_video(video_path)
            print(f"Session ID: {upload_result['session_id']}")
            print(f"Total Frames: {upload_result['total_frames']}")
            print(f"FPS: {upload_result['fps']}")
            print(f"Resolution: {upload_result['resolution']}")

            print("\n" + "="*70)
            print("Segmenting 'blue car' in video...")
            print("="*70)

            segment_result = client.segment_video(text_prompt="blue car", frame_index=0)
            print(f"Objects Found: {segment_result['objects_found']}")
            print(f"Object IDs: {segment_result['object_ids']}")
            print(f"Confidence Scores: {segment_result['confidence_scores']}")

            if segment_result['objects_found'] > 0:
                print("\nSUCCESS! Blue car detected and segmented across all frames!")
            else:
                print("\nNo objects detected. Try different prompts:")
                print("  - 'car', 'vehicle', 'toy car'")
                print("  - Different frame_index values")

            print("\n" + "="*70)
            print("Closing session...")
            print("="*70)
            client.close_session()
            print("Session closed")

        except Exception as e:
            print(f"Error: {e}")
            if client.session_id:
                client.close_session()
    else:
        print(f"\nVideo not found at {video_path}")
        print("Update video_path in script or use segment_image() for images")
