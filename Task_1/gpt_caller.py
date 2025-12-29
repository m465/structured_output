from openai import OpenAI
import json
import time # Import time for sleep
from typing import Dict, Any, Optional
from PIL import Image

from config import API_KEY, MODEL_NAME, TEMPERATURE
from schemas import Invoice
from utils import encode_image_to_base64, parse_json_output

client = OpenAI(api_key=API_KEY)
# --- Common Prompt Parts ---
INVOICE_PROMPT_GENERAL = """
You are an expert invoice parser. Extract the following information from the invoice:
- `vendor_name`: The name of the company or vendor.
- `invoice_id`: The unique identifier for invoice ID or invoice number.
- `discount`: The total discount applied on the invoice.
- `subtotal`: The subtotal amount before tax and discounts.
- `tax_amount`: The tax amount applied on the invoice.
- `total_amount`: The grand total amount including tax.
- `cash`: The total amount customer payed.
- `change`: The amount returned to the customer after payment.
`- `line_items`: A list of dictionaries, where each dictionary represents a line item and contains:
  - `name`: The name, id or description of the item.
  - `quantity`: The quantity of the item (can be decimal).
  - `price`: The unit price of the item.

If a field is not present or cannot be confidently extracted, return `null` for that field.
Ensure all numerical values (subtotal, tax_amount, total_amount, cash, change, quantity, price) are floats.
The output MUST be a JSON object.
"""

OCR_PROMPT = """
Look at this image and read the text visible on the receipt. 
Output the text content exactly as it appears.
"""

# --- RETRY HELPER FUNCTION ---
def call_with_retry(func, *args, **kwargs):
    """
    Tries to call an API function up to 3 times.
    If it hits a Rate Limit (429), it waits and tries again.
    """
    max_retries = 3
    base_delay = 5 # Start with 5 seconds wait
    
    for attempt in range(max_retries):
        try:
            return func(*args, **kwargs)
        except Exception as e:
            error_msg = str(e)
            if "429" in error_msg or "rate limit" in error_msg.lower():
                print(f"  [Rate Limit] Hit 429. Waiting {base_delay}s before retry {attempt+1}/{max_retries}...")
                time.sleep(base_delay)
                base_delay *= 2 # Double the wait time (Exponential Backoff)
            else:
                # If it's a real error (like bad image), print it and give up
                print(f"  [API Error] {e}")
                return None
    return None

# --- Single-Step Extraction ---

def _single_step_no_schema_inner(image: Image.Image):
    base64_image = encode_image_to_base64(image)
    response = client.chat.completions.create(
        model=MODEL_NAME,
        temperature=TEMPERATURE,
        messages=[
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": INVOICE_PROMPT_GENERAL + "\nReturn a raw JSON object."},
                    {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{base64_image}"}},
                ],
            }
        ],
        response_format={"type": "json_object"}
    )
    return parse_json_output(response.choices[0].message.content)

def call_gpt_single_step_no_schema(image: Image.Image) -> Optional[Dict[str, Any]]:
    return call_with_retry(_single_step_no_schema_inner, image)


def _single_step_with_schema_inner(image: Image.Image):
    base64_image = encode_image_to_base64(image)
    completion = client.beta.chat.completions.parse(
        model=MODEL_NAME,
        temperature=TEMPERATURE,
        messages=[
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": INVOICE_PROMPT_GENERAL},
                    {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{base64_image}"}},
                ],
            }
        ],
        response_format=Invoice,
    )
    return completion.choices[0].message.parsed

def call_gpt_single_step_with_schema(image: Image.Image) -> Optional[Invoice]:
    return call_with_retry(_single_step_with_schema_inner, image)

# --- Multi-Step Extraction ---

def _multi_step_ocr_inner(image: Image.Image):
    base64_image = encode_image_to_base64(image)
    response = client.chat.completions.create(
        model=MODEL_NAME,
        temperature=TEMPERATURE,
        messages=[
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": OCR_PROMPT},
                    {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{base64_image}"}},
                ],
            }
        ],
    )
    return response.choices[0].message.content

def call_gpt_multi_step_ocr(image: Image.Image) -> Optional[str]:
    return call_with_retry(_multi_step_ocr_inner, image)


def _multi_step_parse_text_no_schema_inner(text_content: str):
    response = client.chat.completions.create(
        model=MODEL_NAME,
        temperature=TEMPERATURE,
        messages=[
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": INVOICE_PROMPT_GENERAL + "\n\nInvoice Text:\n" + text_content + "\nReturn a raw JSON object."},
                ],
            }
        ],
        response_format={"type": "json_object"}
    )
    return parse_json_output(response.choices[0].message.content)

def call_gpt_multi_step_parse_text_no_schema(text_content: str) -> Optional[Dict[str, Any]]:
    return call_with_retry(_multi_step_parse_text_no_schema_inner, text_content)


def _multi_step_parse_text_with_schema_inner(text_content: str):
    completion = client.beta.chat.completions.parse(
        model=MODEL_NAME,
        temperature=TEMPERATURE,
        messages=[
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": INVOICE_PROMPT_GENERAL + "\n\nInvoice Text:\n" + text_content},
                ],
            }
        ],
        response_format=Invoice,
    )
    return completion.choices[0].message.parsed

def call_gpt_multi_step_parse_text_with_schema(text_content: str) -> Optional[Invoice]:
    return call_with_retry(_multi_step_parse_text_with_schema_inner, text_content)