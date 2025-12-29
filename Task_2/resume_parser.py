import os
import time
import base64
import fitz  
from typing import List, Optional
from openai import OpenAI, RateLimitError
from pydantic import ValidationError
import sys
import os
current_dir = os.path.dirname(os.path.abspath(__file__))
print(current_dir)
parent_dir = os.path.dirname(current_dir)              
sys.path.append(parent_dir)
from Task_1.config import API_KEY, MODEL_NAME, TEMPERATURE
from Task_2.resume_schema import Resume


API_KEY = API_KEY
client = OpenAI(api_key=API_KEY)

MODEL_NAME = MODEL_NAME
RESUME_FOLDER = "sample_resumes"  

# ==========================================
# PART 1: PDF TO IMAGE LOADER (INTEGRATED)
# ==========================================

def pdf_to_base64_images(pdf_path: str, max_pages: int = 2, zoom: float = 2.0) -> List[str]:
    """
    Converts PDF pages to Base64 encoded JPEG images using PyMuPDF.
    """
    if not os.path.exists(pdf_path):
        raise FileNotFoundError(f"File not found: {pdf_path}")

    try:
        doc = fitz.open(pdf_path)
        images = []
        
        # Process only the first few pages
        for i in range(min(len(doc), max_pages)):
            page = doc.load_page(i)
            
            # Zoom in for better resolution (OCR accuracy)
            mat = fitz.Matrix(zoom, zoom)
            pix = page.get_pixmap(matrix=mat)
            
            # Convert to bytes (JPEG)
            img_bytes = pix.tobytes("jpeg")
            
            # Encode to Base64
            b64_str = base64.b64encode(img_bytes).decode("utf-8")
            images.append(b64_str)
            
        doc.close()
        return images
    except Exception as e:
        print(f"Error loading PDF: {e}")
        return []

# ==========================================
# PART 2: AGENTIC PARSER (WITH RETRY LOOP)
# ==========================================

def parse_resume_with_retry(pdf_path: str, max_retries: int = 3) -> Optional[Resume]:
    """
    Parses a resume with an Agentic Loop.
    If validation fails, it tells GPT what went wrong and asks for a fix.
    """
    print(f"\n--- Processing: {os.path.basename(pdf_path)} ---")
    
    # 1. Convert PDF to Images
    images_b64 = pdf_to_base64_images(pdf_path)
    if not images_b64:
        print("Failed to convert PDF to images.")
        return None

    # 2. Build the System Prompt
    system_prompt = """
    You are an expert HR Resume Parser. Extract the candidate's profile into the structured format.
    
    CRITICAL RULES:
    1. **Dates**: Use YYYY-MM format. If currently employed, use "Present".
    2. **Achievements**: In Work Experience, do not list duties. Extract quantified achievements (e.g., "Increased revenue by 20%"). 
       If no numbers exist, summarize the impact strictly.
    3. **Education**: Ensure dates are logical (End date > Start date).
    """

    # 3. Build Initial Messages
    messages = [
        {"role": "system", "content": system_prompt},
        {
            "role": "user", 
            "content": [
                {"type": "text", "text": "Extract information from these resume pages."}
            ]
        }
    ]
    
    # Append images to user message
    for img in images_b64:
        messages[1]["content"].append(
            {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{img}"}}
        )

    # 4. The Loop
    for attempt in range(max_retries):
        try:
            print(f"  Attempt {attempt + 1}/{max_retries}: Sending to GPT-4o-mini...")
            
            completion = client.beta.chat.completions.parse(
                model=MODEL_NAME,
                messages=messages,
                response_format=Resume,
                temperature=TEMPERATURE,
            )
            
            # If we reach this line, Pydantic validation PASSED!
            parsed_data = completion.choices[0].message.parsed
            print("  ✅ Success! Valid JSON extracted.")
            return parsed_data

        except ValidationError as e:
            print(f"  ❌ Validation Failed on Attempt {attempt + 1}.")
            
            # Format the error message for GPT
            error_details = []
            for err in e.errors():
                loc = " -> ".join(str(x) for x in err['loc'])
                msg = err['msg']
                error_details.append(f"- Field '{loc}': {msg}")
            
            error_summary = "\n".join(error_details)
            print(f"     Errors:\n{error_summary}")
            
            # If we have retries left, feed feedback loop
            if attempt < max_retries - 1:
                print("     ↺ Feeding errors back to GPT for correction...")
                messages.append({
                    "role": "user",
                    "content": f"Your previous output was invalid. Please fix the following errors and re-generate the JSON:\n{error_summary}"
                })
                
        except RateLimitError:
            print("  ⚠️ Rate Limit Hit. Sleeping 10s...")
            time.sleep(10)
            
        except Exception as e:
            print(f"  ⚠️ Unexpected Error: {e}")
            break

    print("  ❌ Extraction failed after maximum retries.")
    return None

# ==========================================
# PART 3: MAIN EXECUTION
# ==========================================

def main():
    if not os.path.exists(RESUME_FOLDER):
        os.makedirs(RESUME_FOLDER)
        print(f"Created folder '{RESUME_FOLDER}'. Please put PDF resumes inside and run again.")
        return

    files = [f for f in os.listdir(RESUME_FOLDER) if f.lower().endswith(".pdf")]
    
    if not files:
        print(f"No PDFs found in '{RESUME_FOLDER}'. Please add some files.")
        return

    for filename in files:
        file_path = os.path.join(RESUME_FOLDER, filename)
        
        start_time = time.time()
        result = parse_resume_with_retry(file_path)
        end_time = time.time()

        if result:
            # Print a snippet of the result
            print("\n  --- Extraction Summary ---")
            print(f"  Candidate: {result.personal_info.full_name}")
            print(f"  Education: {len(result.education)} entries")
            print(f"  Experience: {len(result.work_experience)} entries")
            print(f"  Skills: {len(result.skills)} categories")
            print(f"  Time Taken: {end_time - start_time:.2f}s")
            
            # Optionally save to JSON file
            output_filename = filename.replace(".pdf", ".json")
            with open(output_filename, "w", encoding="utf-8") as f:
                f.write(result.model_dump_json(indent=2))
            print(f"  Saved full JSON to: {output_filename}")
        else:
            print("  Skipping file due to extraction failure.")

if __name__ == "__main__":
    main()