import base64
import io
import json 
from PIL import Image
from pydantic import ValidationError

def encode_image_to_base64(image: Image.Image) -> str:
    """Encodes a PIL Image object to a base64 string."""
    buffered = io.BytesIO()
    if image.mode != 'RGB':
        image = image.convert('RGB')
    image.save(buffered, format="JPEG")
    return base64.b64encode(buffered.getvalue()).decode("utf-8")

def parse_json_output(json_string: str):
    """
    Parses a JSON string and handles potential parsing errors.
    Returns a dictionary or None on error.
    """
    try:
        return json.loads(json_string)
    except json.JSONDecodeError as e:
        print(f"JSON Decode Error: {e}")
        print(f"Problematic JSON string: {json_string[:500]}...")
        return None

def validate_and_parse_pydantic(data: dict, schema: type):
    """
    Validates a dictionary against a Pydantic schema.
    Returns a Pydantic object or None on validation error.
    """
    try:
        return schema.model_validate(data)
    except ValidationError as e:
        print(f"Pydantic Validation Error: {e}")
        return None