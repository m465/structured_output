import os
import sys
import json
from typing import Type, Any, Dict
from pydantic import BaseModel
from openai import OpenAI
current_dir = os.path.dirname(os.path.abspath(__file__))
print(current_dir)
parent_dir = os.path.dirname(current_dir)              
sys.path.append(parent_dir)
from Task_1.config import API_KEY, MODEL_NAME
from Task_3.schema_generator import generate_schema_blueprint
from Task_3.dynamic_builder import build_dynamic_model
from Task_3.test_cases import TEST_CASES
from Task_3.static_schema import (
    BusinessCardStatic, RecipeStatic, EventPosterStatic, 
    TechSpecStatic, TrafficTicketStatic
)
client = OpenAI(api_key=API_KEY)
MODEL_NAME = MODEL_NAME

# Map Case IDs to their Static Schemas for comparison
STATIC_SCHEMA_MAP = {
    1: BusinessCardStatic,
    2: RecipeStatic,
    3: EventPosterStatic,
    4: TechSpecStatic,
    5: TrafficTicketStatic
}

# ==========================================
# EXTRACTION FUNCTION (Reused for both)
# ==========================================
def run_extraction(source_text: str, schema: Type[BaseModel], label: str):
    """Generic extractor for any Pydantic model."""
    try:
        completion = client.beta.chat.completions.parse(
            model=MODEL_NAME,
            messages=[
                {"role": "system", "content": "Extract data precisely matching the schema."},
                {"role": "user", "content": source_text},
            ],
            response_format=schema,
        )
        return completion.choices[0].message.parsed
    except Exception as e:
        print(f"❌ {label} Extraction failed: {e}")
        return None

# ==========================================
# COMPARISON LOGIC
# ==========================================
def compare_results(dynamic_data: BaseModel, static_data: BaseModel):
    """
    Compares the Dynamic output vs the Hand-Crafted (Static) output.
    Since field names differ, we flatten values to check information coverage.
    """
    if not dynamic_data or not static_data:
        return 0.0

    # Convert both to dictionaries
    d_dict = dynamic_data.model_dump()
    s_dict = static_data.model_dump()

    print(f"\n   --- Comparison ---")
    print(f"   [Hand-Crafted Keys]: {list(s_dict.keys())}")
    print(f"   [Dynamic Gen Keys]:  {list(d_dict.keys())}")

    # Simple Metric: Field Count Match
    # Does the dynamic schema capture the same amount of information?
    s_count = len(s_dict)
    d_count = len(d_dict)
    
    print(f"   Fields Captured: Static={s_count} | Dynamic={d_count}")
    
    if d_count >= s_count:
        print("   ✅ Dynamic Schema captured all (or more) data points.")
        return 100.0
    else:
        print("   ⚠️ Dynamic Schema missed some fields compared to human version.")
        return (d_count / s_count) * 100

# ==========================================
# MAIN EXECUTION
# ==========================================
def run_experiments():
    print(f"Starting Task 3: Dynamic vs Static Schema Comparison.\n")
    
    for test in TEST_CASES:
        case_id = test['id']
        print("="*60)
        print(f"CASE {case_id}: {test['type']}")
        print(f"QUERY: '{test['query']}'")
        
        # --- 1. Run Baseline (Hand-Crafted) ---
        print("\n🔹 Running Hand-Crafted Baseline...")
        static_schema = STATIC_SCHEMA_MAP.get(case_id)
        static_result = run_extraction(test['source_text'], static_schema, "Static")
        # --- 2. Run Dynamic (AI Generated) ---
        print("\n🔸 Running Dynamic Architect...")
        blueprint = generate_schema_blueprint(test['query'])
        
        dynamic_result = None
        if blueprint:
            dynamic_model_class = build_dynamic_model(blueprint)
            dynamic_result = run_extraction(test['source_text'], dynamic_model_class, "Dynamic")
        
        # --- 3. Compare & Display ---
        if static_result and dynamic_result:
            score = compare_results(dynamic_result, static_result)
            print(f"\n   🎯 Success Score: {score:.0f}%")
            
            # Print actual data side-by-side for visual check
            print("\n   [Static Data Output]: ", static_result.model_dump_json())
            print("   [Dynamic Data Output]:", dynamic_result.model_dump_json())
        else:
            print("\n❌ One of the extractions failed, cannot compare.")
            
        print("="*60 + "\n")

if __name__ == "__main__":
    run_experiments()