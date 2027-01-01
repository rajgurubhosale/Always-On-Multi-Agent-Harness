from pydantic import BaseModel,Field
from pathlib import Path

WORKSPACE = (Path(__file__).resolve().parents[3] / "workspace").resolve()
WORKSPACE.mkdir(parents=True, exist_ok=True)


def _resolve_workspace_path(filename: str) -> Path:
    """Resolve a path inside WORKSPACE and block directory traversal."""
    WORKSPACE.mkdir(parents=True, exist_ok=True)
    target = (WORKSPACE / filename).resolve()
    if not target.is_relative_to(WORKSPACE) or target == WORKSPACE:
        raise ValueError(f"Access denied: '{filename}' must be a file inside workspace")
    return target


class FilePath(BaseModel):
    filepath: str = Field(...,description='the file path to look what exist here')

def get_file_path():
    pass


    

class ReadFileInput(BaseModel):
    filename: str = Field(..., description="The name of the file to read")

class WriteInFile(BaseModel):
    filename: str = Field(..., description="The name of the file to write")
    content: str = Field(...,description="content to write in the file!")


class StringReplaceInput(BaseModel):
    filename: str = Field(..., description="The name of the file to edit")
    old_string: str = Field(..., description="The exact existing text to replace")
    new_string: str = Field(..., description="The new text to replace it with")


def read_from_file(filename: str) -> str:
    """Read a text file from the workspace and return its contents."""
    filepath = _resolve_workspace_path(filename)
    print("TOOL RUNNING: reading from file")
    with open(filepath, "r", encoding="utf-8") as f:
        return f.read()


def write_in_file(filename: str, content: str) -> str:
    """Write text to a file in the workspace, replacing its contents."""
    filepath = _resolve_workspace_path(filename)
    filepath.parent.mkdir(parents=True, exist_ok=True)
    print("TOOL RUNNING: writing in file")
    with open(filepath, "w", encoding="utf-8") as f:
        f.write(content)
    return f"Wrote {len(content)} characters to {filepath.relative_to(WORKSPACE)}"


def string_replace(filename: str, old_string: str, new_string: str) -> str:
    """Replace an exact string in a workspace file."""
    filepath = _resolve_workspace_path(filename)
    print("TOOL RUNNING: replacing string in file")

    with open(filepath, "r", encoding="utf-8") as f:
        content = f.read()

    if not old_string or old_string not in content:
        return f"Error: '{old_string}' not found in {filename}"
    if content.count(old_string) > 1:
        return f"Error: '{old_string}' appears multiple times in {filename}"

    with open(filepath, "w", encoding="utf-8") as f:
        f.write(content.replace(old_string, new_string, 1))

    return f"Updated {filename}"
