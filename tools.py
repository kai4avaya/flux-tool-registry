# TOOL Helpers

import inspect
from typing import Callable, Any, Dict, List, Optional, Union

# Mapping of Python types to their corresponding JSON Schema types
# This map handles basic types required for LLM tool calling.
JSON_TYPE_MAP = {
    str: "string",
    int: "integer",
    float: "number",
    bool: "boolean",
    list: "array",
    dict: "object",
    # We include 'Any' and 'Optional' and 'Union' for slightly better handling
    Any: "string", # Default to string if type is truly generic
}

def _get_json_type(py_type: Any) -> str:
    """
    Attempts to map a Python type hint to a JSON Schema type string.
    
    If the type is a Union (like Optional), it simplifies to the primary type
    or defaults to 'string' if complex or unspecified.
    """
    if py_type is inspect.Parameter.empty:
        # If no annotation is provided, default to string
        return "string"
        
    # Handle Optional[T] or Union[T, None]
    if hasattr(py_type, '__origin__') and py_type.__origin__ is Union:
        # Get all non-None types in the Union
        args = [arg for arg in py_type.__args__ if arg is not type(None)]
        if len(args) == 1:
            # If it's effectively Optional[T], use T's type
            py_type = args[0]
        else:
            # For complex Unions, default to 'object' or 'string'
            return "string" 

    # Handle standard types
    return JSON_TYPE_MAP.get(py_type, "string") # Default to 'string' if unknown

def extract_function_schema(func: Callable) -> Dict[str, Any]:
    """
    Generates a function declaration schema dictionary suitable for LLM tool calling.

    Args:
        func: The Python callable function to inspect.

    Returns:
        A dictionary structured according to the Generative AI function declaration schema.
    """
    
    # 1. Get Function Name and Description (from docstring)
    function_name = func.__name__
    function_description = (func.__doc__ or f"A tool named {function_name}.").strip()

    # 2. Inspect Function Signature for Parameters
    sig = inspect.signature(func)
    parameters_properties: Dict[str, Dict[str, Any]] = {}
    required_params: List[str] = []

    for name, param in sig.parameters.items():
        # Check if the parameter is required (no default value)
        if param.default is inspect.Parameter.empty:
            required_params.append(name)

        # Map Python type annotation to JSON schema type
        json_type = _get_json_type(param.annotation)
        
        # Build the property schema for this parameter
        prop_schema = {"type": json_type}

        parameters_properties[name] = prop_schema
        
    # 3. Assemble the Final Schema
    schema = {
        "name": function_name,
        "description": function_description,
        "parameters": {
            "type": "OBJECT",
            "properties": parameters_properties,
            # Only include 'required' if there are mandatory arguments
            **({"required": required_params} if required_params else {})
        }
    }

    return schema


# TOOL
# --- The metaclass that maintains a global registry ---
class ToolMeta(type):
    registry: dict[str, dict[str, Any]] = {}
    funcs: dict[str, Callable[[Any, ...], Any]] = {}

    def __call__(cls, func: Callable, *args, **kwargs):
        # When you do @Tool on a function, this __call__ runs
        obj = super().__call__(func, *args, **kwargs)
        # Register immediately
        cls.registry[func.__name__] = obj.schema
        cls.funcs[func.__name__] = func
        return obj
        
# --- The decorator class itself ---
class Tool(metaclass=ToolMeta):
    def __init__(self, func: Callable):
        self.func = func
        self.schema = extract_function_schema(func)

    def __call__(self, *args, **kwargs):
        # Make the decorated function still callable
        return self.func(*args, **kwargs)


# example

# --- Example free functions ---
@Tool
def hammer(x: str):
    """Hammer something."""
    return f"Hammering {x}"

@Tool
def saw(x: str):
    """Saw something."""
    return f"Sawing {x}"


def main():
    
    # --- Demo ---
    print("Registry:", ToolMeta.registry)
    print("Funcs:", ToolMeta.funcs)
    print("Call hammer:", hammer("nail"))
    print("Call saw:", saw("wood"))


if __name__ == "__main__":
    main()

    
