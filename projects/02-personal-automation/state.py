"""The agent's three stores: configuration, memory and run log (chapter 20)."""
import json
from pathlib import Path

BASE = Path(__file__).resolve().parent


def read(name: str, default):
    path = BASE / name
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else default


def write(name: str, data) -> None:
    path = BASE / name
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    tmp.replace(path)  # atomic write: either the old file or the new one, never half of it


def config() -> dict:
    return read("config.json", read("config.example.json", {}))


def memory() -> dict:
    """Learned preferences, e.g. {"ignore_senders": [...], "notes": [...]}. You edit it yourself."""
    return read("memory.json", {"ignore_senders": [], "important_senders": [], "notes": []})


def last_run() -> dict:
    runs = read("runs.json", [])
    return runs[-1] if runs else {}


def record_run(entry: dict) -> None:
    runs = read("runs.json", [])
    runs.append(entry)
    write("runs.json", runs)
