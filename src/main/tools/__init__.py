from openai import pydantic_function_tool

from .file_tools import ReadFileInput, read_from_file, WriteInFile, write_in_file

TOOL_REGISTRY = {
    "read_from_file": (ReadFileInput, read_from_file),
    "write_in_file": (WriteInFile, write_in_file),
}

tools = [
    pydantic_function_tool(args_class, name=name)
    for name, (args_class, _) in TOOL_REGISTRY.items()
]