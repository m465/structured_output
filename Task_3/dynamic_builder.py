from typing import List, Type, Any
from pydantic import BaseModel, create_model, Field
from Task_3.schema_generator import DynamicSchemaRequest, DataType

def get_python_type(type_enum: DataType) -> Any:
    """
    Maps our string 'DataType' enum to actual Python class types.
    """
    if type_enum == DataType.INTEGER:
        return int
    elif type_enum == DataType.FLOAT:
        return float
    elif type_enum == DataType.BOOLEAN:
        return bool
    elif type_enum == DataType.LIST_OF_STRINGS:
        return List[str]
    else:
        return str

def build_dynamic_model(blueprint: DynamicSchemaRequest) -> Type[BaseModel]:
    """
    The Magic Function.
    Converts a JSON Blueprint into a valid, executable Pydantic Class.
    """
    print(f"🔨 Building dynamic Pydantic model: '{blueprint.model_name}'...")
    
    field_definitions = {}

    for field_def in blueprint.fields:
        python_type = get_python_type(field_def.data_type)
        
        field_info = Field(..., description=field_def.description)
        field_definitions[field_def.name] = (python_type, field_info)

    dynamic_class = create_model(
        blueprint.model_name,
        **field_definitions 
    )

    print(f"✅ Model '{blueprint.model_name}' built successfully with {len(field_definitions)} fields.")
    return dynamic_class