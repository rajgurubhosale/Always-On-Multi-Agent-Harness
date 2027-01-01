from openai import pydantic_function_tool

from .file_tools import ReadFileInput, read_from_file, WriteInFile, write_in_file
from .bash.bash_tool import RunBash, bash

TOOL_REGISTRY = {
    "read_from_file": (ReadFileInput, read_from_file),
    "write_in_file": (WriteInFile, write_in_file),
    "bash": (RunBash, bash),
}

tools = [
    pydantic_function_tool(args_class, name=name)
    for name, (args_class, _) in TOOL_REGISTRY.items()
]