"""Tools with a contract, validation and useful results (chapter 6).

Runs without an API key: the final block simulates model requests,
valid and invalid, and shows what the model would receive in each case.
"""
import json
from pathlib import Path

from jsonschema import Draft202012Validator

BASE_FOLDER = Path.cwd().resolve()
MAX_CHARS = 2000
TASKS: list[dict] = []  # example in-memory store

TOOLS = [
    {
        "name": "read_file",
        "description": (
            "Reads a text file from the project folder. "
            "Use it when the user asks to see or review a specific document. "
            "Not for binary files or files outside the project folder. "
            f"Returns at most {MAX_CHARS} characters starting at 'start'; "
            "if the file is longer, says how to ask for the rest."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "path": {"type": "string", "description": "Path relative to the project folder, for example notes/minutes.md."},
                "start": {"type": "integer", "minimum": 0, "description": "Character to start from. Omit to read from the beginning."},
            },
            "required": ["path"],
            "additionalProperties": False,
        },
    },
    {
        "name": "create_task",
        "description": (
            "Creates a task in the project list. "
            "Use it only when the user explicitly asks to record a task. "
            "Returns the identifier of the new task."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "title": {"type": "string", "maxLength": 80, "description": "Short title, at most 80 characters."},
                "priority": {"type": "string", "enum": ["high", "medium", "low"], "description": "Initial priority."},
                "tags": {"type": "array", "items": {"type": "string"}, "description": "Tags to classify the task. May be empty."},
            },
            "required": ["title", "priority"],
            "additionalProperties": False,
        },
    },
]


def validate(arguments: dict, schema: dict) -> list[str]:
    """Returns the list of validation errors (empty if the arguments are correct)."""
    validator = Draft202012Validator(schema)
    errors = sorted(validator.iter_errors(arguments), key=lambda e: list(e.path))
    return [f"{'/'.join(map(str, e.path)) or 'arguments'}: {e.message}" for e in errors]


def read_file(path: str, start: int = 0) -> dict:
    target = (BASE_FOLDER / path).resolve()
    if not target.is_relative_to(BASE_FOLDER):
        return {"success": False, "content": "Path not allowed: it is outside the project folder."}
    if not target.is_file():
        existing = ", ".join(sorted(p.name for p in target.parent.glob("*"))[:10]) if target.parent.is_dir() else "none"
        return {"success": False, "content": f"File '{path}' does not exist. Files in that folder: {existing}."}
    try:
        text = target.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        return {"success": False, "content": f"'{path}' is not a UTF-8 text file."}
    chunk = text[start:start + MAX_CHARS]
    remaining = len(text) - (start + len(chunk))
    notice = f"\n[{remaining} characters left. Ask with start={start + len(chunk)} to continue.]" if remaining > 0 else ""
    return {"success": True, "content": chunk + notice}


def create_task(title: str, priority: str, tags: list[str] | None = None) -> dict:
    task = {"id": f"TK-{len(TASKS) + 1:04d}", "title": title, "priority": priority, "tags": tags or []}
    TASKS.append(task)
    return {"success": True, "task_id": task["id"], "content": f"Task {task['id']} created with priority {priority}."}


FUNCTIONS = {"read_file": read_file, "create_task": create_task}
SCHEMAS = {t["name"]: t["input_schema"] for t in TOOLS}


def run_tool(name: str, arguments: dict) -> str:
    """Validates, runs and always returns a JSON text with 'success' and 'content'."""
    if name not in FUNCTIONS:
        result = {"success": False, "content": f"Unknown tool: {name}. Available: {', '.join(FUNCTIONS)}."}
    elif errors := validate(arguments, SCHEMAS[name]):
        result = {"success": False, "content": "Invalid arguments: " + "; ".join(errors)}
    else:
        try:
            result = FUNCTIONS[name](**arguments)
        except Exception as e:
            result = {"success": False, "content": f"Error running {name}: {type(e).__name__}: {e}"}
    return json.dumps(result, ensure_ascii=False)


if __name__ == "__main__":
    tests = [
        ("create_task", {"title": "Review budget", "priority": "high"}),
        ("create_task", {"title": "No priority"}),
        ("create_task", {"title": "X", "priority": "urgent", "color": "red"}),
        ("read_file", {"path": "../../etc/passwd"}),
        ("read_file", {"path": "does_not_exist.md"}),
        ("read_file", {"path": Path(__file__).name, "start": 0}),
        ("delete_everything", {}),
    ]
    for name, arguments in tests:
        print(f"{name}({arguments})\n  -> {run_tool(name, arguments)[:200]}\n")
