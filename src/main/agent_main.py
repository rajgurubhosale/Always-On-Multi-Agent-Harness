from openai import OpenAI,pydantic_function_tool
from dotenv import load_dotenv
import os

from main.tools import *
from main.model_client import ModelClient

load_dotenv()

BASE_URL = os.getenv("BASE_URL", "")
APIKEY = os.environ["MESH_MAIN_HARNESS_KEY"]
MODEL = os.environ["MODEL"]




model = ModelClient(base_url=BASE_URL, api_key=APIKEY, model=MODEL, temperature=0.2, timeout=60)


SYSTEM_PROMPT = """You are a helpful assistant with these tools:
- read_from_file: use it to read a file in the workspace.
- write_in_file: use it to create or overwrite a file in the workspace.
- string_replace: use it to replace an exact string in an existing file in the workspace (prefer this over write_in_file for small edits).
- bash: use it to run shell commands or Python code in a sandbox.


Rules:
- Use a tool whenever the task needs one. Otherwise, answer directly.
- If a tool returns an error, read it and try again, or explain the problem to the user.
- Only claim a file was read or written after the tool confirms it.
- When the task is done, give a short final answer.

About the sandbox:
- It starts in /sandbox, which is the same folder as the workspace.
- There is no internet access, so you cannot install packages or download anything.
- Commands are killed after 30 seconds and long output is cut off.

- Use a tool whenever the task needs one. Otherwise, answer directly.
- If a tool returns an error, read it and try again, or explain the problem to the user.
- Only claim a file was read or written after the tool confirms it.
- Only claim a command worked after checking its exit code (0 means success).
- Do not delete files unless the user asks you to.
- When the task is done, give a short final answer.
"""




def run_agent(messages: list[dict], max_steps: int = 5) -> str | None:
    """Run the model/tool loop on messages until a final answer or max_steps."""
    reply, _ = model.invoke(messages=messages, tools=tools)
    messages.append(reply.model_dump(exclude_none=True))

    steps = 0
    while reply.tool_calls and steps < max_steps:
        steps += 1
        for call in reply.tool_calls:
            try:
                args_class, function = TOOL_REGISTRY.get(call.function.name, (None, None))
                if args_class is None or function is None:
                    raise ValueError(f"Unknown tool: {call.function.name}")
                args = args_class.model_validate_json(call.function.arguments)
                result = function(**args.model_dump())
            except Exception as e:
                result = f"Error: {e}"

            messages.append({
                "role": "tool",
                "tool_call_id": call.id,
                "content": str(result),
            })

        reply, _ = model.invoke(messages=messages, tools=tools)
        messages.append(reply.model_dump(exclude_none=True))

    return reply.content


if __name__ == "__main__":
    messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    for i in range(5):
        print(f"Iteration {i + 1}")
        question = input("Enter your question: ")
        messages.append({"role": "user", "content": question})
        answer = run_agent(messages)
        print("Final answer:")
        print(answer)
