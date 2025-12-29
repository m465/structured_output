import os
from enum import Enum
from typing import List
from pydantic import BaseModel, Field
from openai import OpenAI
import sys
current_dir = os.path.dirname(os.path.abspath(__file__))
print(current_dir)
parent_dir = os.path.dirname(current_dir)              
sys.path.append(parent_dir)
from Task_1.config import API_KEY, MODEL_NAME
client = OpenAI(api_key=API_KEY)
MODEL_NAME = MODEL_NAME

class DataType(str, Enum):
    """Allowed data types for our dynamic fields."""
    STRING = "string"
    INTEGER = "integer"
    FLOAT = "float"
    BOOLEAN = "boolean"
    LIST_OF_STRINGS = "list[str]"

class FieldDefinition(BaseModel):
    """Defines a single field in the dynamic schema."""
    name: str = Field(..., description="Snake_case name of the field (e.g., 'flight_number').")
    data_type: DataType = Field(..., description="The Python data type for this field.")
    description: str = Field(..., description="A short description for the extractor to understand what to look for.")

class DynamicSchemaRequest(BaseModel):
    """The full blueprint for the new Pydantic model we want to build."""
    model_name: str = Field(..., description="PascalCase name for the model (e.g., 'BoardingPass').")
    fields: List[FieldDefinition] = Field(..., description="List of fields to extract.")

def generate_schema_blueprint(user_query: str) -> DynamicSchemaRequest:
    """
    Takes a plain English request and returns a structured Blueprint 
    defining what fields to extract and their types.
    """
    system_prompt = """
    You are an expert Data Architect.
    Your goal is to design a flat JSON schema based on the user's extraction request.
    
    Rules:
    1. specific_names: Use precise snake_case names (e.g., 'total_amount', not 'price').
    2. types: Choose the most appropriate data type from the allowed Enum.
       - Use 'float' for currency/money.
       - Use 'integer' for counts or years.
       - Use 'list[str]' if the user asks for a list of items (e.g., 'ingredients').
    3. descriptions: Write clear instructions for the extractor (e.g., "The total cost including tax").
    """

    print(f"Architect is thinking about: '{user_query}'...")

    try:
        completion = client.beta.chat.completions.parse(
            model=MODEL_NAME,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": f"Create a schema to: {user_query}"},
            ],
            response_format=DynamicSchemaRequest,
        )
        blueprint = completion.choices[0].message.parsed
        print(f"✅ Blueprint created: {blueprint.model_name} with {len(blueprint.fields)} fields.")
        return blueprint

    except Exception as e:
        print(f"❌ Architect failed: {e}")
        return None