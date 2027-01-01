from pydantic import BaseModel,Field
from pathlib import Path
import docker
import atexit

WORKSPACE = (Path(__file__).resolve().parents[4] / "workspace").resolve()
WORKSPACE.mkdir(exist_ok=True)
IMAGE = "harness-sandbox"

TIMEOUT = 30
MAX_OUTPUT = 5000

def start_container():
    try:
        client = docker.from_env()
        client.ping()
    except docker.errors.DockerException:
        raise ConnectionError("Docker is not running. Start Docker Desktop first.")

    container = client.containers.run(
        IMAGE,
        command=["sleep", "infinity"],
        detach=True,
        working_dir="/sandbox",
        volumes={str(WORKSPACE): {"bind": "/sandbox", "mode": "rw"}},
        mem_limit="512m",
        memswap_limit="512m",
        pids_limit=50,
        network_disabled=True,
        security_opt=["no-new-privileges"],
        cap_drop=["ALL"],
        read_only=True,
        tmpfs={"/tmp": "size=64m"},
    )
    atexit.register(container.remove, force=True)  # cleanup on exit
    return container


container = None


def _get_container():
    global container
    if container is None:
        container = start_container()
    return container


class RunBash(BaseModel):
    """Run a bash command in a sandbox. Files in the workspace folder are in /sandbox."""
    command: str = Field(description="The bash command to run")


def bash(command: str) -> str:
    """Run a shell command and return its output."""
    safe = f"set -o pipefail; ({command}\n) 2>&1 | head -c {MAX_OUTPUT + 1}"
    res = _get_container().exec_run(["timeout", "-s", "KILL", str(TIMEOUT), "bash", "-c", safe])

    data = res.output or b""
    output = data[:MAX_OUTPUT].decode(errors="replace")

    if len(data) > MAX_OUTPUT:
        output += "\n...[truncated]"
    if res.exit_code == 137:
        output += f"\nError: killed (over {TIMEOUT}s or out of memory)"

    return f"exit code: {res.exit_code}\n{output}"


if __name__ == "__main__":
    print(bash("whoami"))     # sandbox
    print(bash("echo hi"))    # hi
    print(bash("sleep 60"))   # exit code 137 after 30s