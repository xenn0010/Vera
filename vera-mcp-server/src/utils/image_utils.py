import base64
import os

def encode_image_to_base64(image_path: str) -> str:
    """
    Reads an image file and converts it to a Base64 string.
    """
    if not os.path.exists(image_path):
        raise FileNotFoundError(f"Image file not found: {image_path}")
        
    with open(image_path, "rb") as image_file:
        encoded_string = base64.b64encode(image_file.read()).decode('utf-8')
        
    return f"data:image/jpeg;base64,{encoded_string}"
