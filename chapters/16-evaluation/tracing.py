"""Agent trace in JSON Lines format: one line per event (chapter 16)."""
import json
import time
from pathlib import Path


class Trace:
    def __init__(self, path: str | Path, run_id: str):
        self.path, self.run_id = Path(path), run_id
        self.start = time.monotonic()

    def event(self, kind: str, name: str, input=None, output=None, input_tokens: int = 0, output_tokens: int = 0) -> None:
        record = {
            "run": self.run_id,
            "t": round(time.monotonic() - self.start, 3),
            "kind": kind,            # "model", "tool", "final", "stop"
            "name": name,
            "input": input,
            "output": output if not isinstance(output, str) else output[:500],
            "input_tokens": input_tokens,
            "output_tokens": output_tokens,
        }
        with self.path.open("a", encoding="utf-8") as f:
            f.write(json.dumps(record, ensure_ascii=False, default=str) + "\n")


def read_trace(path: str | Path, run_id: str | None = None) -> list[dict]:
    events = [json.loads(l) for l in Path(path).read_text(encoding="utf-8").splitlines() if l.strip()]
    return [e for e in events if run_id is None or e["run"] == run_id]


def tools_used(events: list[dict]) -> list[str]:
    return [e["name"] for e in events if e["kind"] == "tool"]
