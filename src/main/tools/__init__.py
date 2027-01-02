from openai import pydantic_function_tool

from .file_tools import (
    ReadFileInput,
    read_from_file,
    WriteInFile,
    write_in_file,
    StringReplaceInput,
    string_replace,
)
from .bash.bash_tool import RunBash, bash

TOOL_REGISTRY = {
    "read_from_file": (ReadFileInput, read_from_file),
    "write_in_file": (WriteInFile, write_in_file),
    "string_replace": (StringReplaceInput, string_replace),
    "bash": (RunBash, bash),
}

tools = [
    pydantic_function_tool(TOOL_REGISTRY[name][0], name=name)
    for name in sorted(TOOL_REGISTRY)
]