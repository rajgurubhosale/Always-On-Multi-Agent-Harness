from pydantic import BaseModel,Field


from pathlib import Path

working_dir = Path(__file__).parent

class FilePath(BaseModel):
    filepath: str = Field(...,description='the file path to look what exist here')

def get_file_path():
    pass


    

class ReadFileInput(BaseModel):
    filename: str = Field(..., description="The name of the file to read")

class WriteInFile(BaseModel):
    filename: str = Field(..., description="The name of the file to read")
    content: str = Field(...,description="content to write in the file!")


def read_from_file(filename: str) -> str:
    """Read a text file from the workspace and return its contents."""

    filepath = working_dir / filename

    print("TOOL RUNNING: reading from file")
    with open(filepath, "r") as f:
        c = f.readlines()

    return "".join(c)


def write_in_file(filename: str, content: str):
    """Write text to a file in the workspace, replacing its contents."""

    print("TOOL RUNNING: writing in file")
    filepath = working_dir / filename
    with open(filepath, "w") as f:
        f.write(content)
        f.close()
