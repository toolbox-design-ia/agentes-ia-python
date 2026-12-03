"""Minimal agent: the full loop without agent libraries (chapter 5)."""
import json
import os
from pathlib import Path

from anthropic import Anthropic
from dotenv import load_dotenv

load_dotenv()

# Tools can only read inside this folder.
ALLOWED_FOLDER = Path.cwd().resolve()

TOOLS = [
    {
        "name": "read_file",
        "description": "Reads a text file from the working folder and returns its content.",
        "input_schema": {
            "type": "object",
            "properties": {
                "path": {"type": "string", "description": "Relative path of the file, for example README.md."}
            },
            "required": ["path"],
        },
    },
    {
        "name": "list_directory",
        "description": "Lists the files and folders of a path inside the working folder.",
        "input_schema": {
            "type": "object",
            "properties": {
                "path": {"type": "string", "description": "Relative path of the folder. Use . for the working folder."}
            },
            "required": ["path"],
        },
    },
]


def safe_path(path: str) -> Path:
    """Turns the requested path into an absolute one and checks it stays inside the allowed folder."""
    full_path = (ALLOWED_FOLDER / path).resolve()
    if not full_path.is_relative_to(ALLOWED_FOLDER):
        raise PermissionError(f"{path} is outside the working folder")
    return full_path


def read_file(path: str) -> str:
    try:
        return safe_path(path).read_text(encoding="utf-8")
    except FileNotFoundError:
        return f"[Error] File not found: {path}"
    except Exception as e:
        return f"[Error] {type(e).__name__}: {e}"


def list_directory(path: str) -> str:
    try:
        entries = sorted(p.name for p in safe_path(path).iterdir())
        return "\n".join(entries) if entries else "[Empty folder]"
    except FileNotFoundError:
        return f"[Error] Folder not found: {path}"
    except Exception as e:
        return f"[Error] {type(e).__name__}: {e}"


TOOL_REGISTRY = {
    "read_file": read_file,
    "list_directory": list_directory,
}

SYSTEM_PROMPT = """You are an agent that answers questions about the files in a folder.
Use the tools only when you need data from the files.
Answer as soon as you have enough information.
Do not make up tool results.
If a tool fails, try a simple alternative or explain the failure.
Answer in the language of the user's request."""


def run_tool(name: str, arguments: dict) -> str:
    """Looks up the function in the registry and runs it. Always returns text."""
    function = TOOL_REGISTRY.get(name)
    if function is None:
        return f"[Error] Unknown tool: {name}"
    try:
        return function(**arguments)
    except Exception as e:
        return f"[Error in {name}] {type(e).__name__}: {e}"


def run_agent(request: str, max_steps: int = 10, client=None) -> str:
    client = client or Anthropic()
    messages = [{"role": "user", "content": request}]
    total_input = total_output = 0

    for step in range(1, max_steps + 1):
        response = client.messages.create(
            model=os.environ["MODEL_STRONG"],
            max_tokens=4096,
            system=SYSTEM_PROMPT,
            tools=TOOLS,
            messages=messages,
        )
        total_input += response.usage.input_tokens
        total_output += response.usage.output_tokens
        print(f"[Step {step}] stop_reason={response.stop_reason} "
              f"input_tokens={response.usage.input_tokens}")

        if response.stop_reason == "end_turn":
            text = "".join(b.text for b in response.content if b.type == "text")
            print(f"[Done] input tokens: {total_input}, output tokens: {total_output}")
            return text

        if response.stop_reason != "tool_use":
            # max_tokens, refusal or another reason: stop in a controlled way.
            return f"[Stopped] The model stopped with stop_reason={response.stop_reason}"

        messages.append({"role": "assistant", "content": response.content})
        results = []
        for block in response.content:
            if block.type != "tool_use":
                continue
            print(f"[Action] {block.name}({json.dumps(block.input, ensure_ascii=False)})")
            observation = run_tool(block.name, block.input)
            print(f"[Observation] {observation[:120]}")
            results.append({
                "type": "tool_result",
                "tool_use_id": block.id,
                "content": observation,
            })
        messages.append({"role": "user", "content": results})

    return f"[Limit] The agent reached {max_steps} steps without finishing the task."


if __name__ == "__main__":
    print(run_agent("Which files are in this folder and what is README.md about?"))
