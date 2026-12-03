"""Real cost of each call, usage log and loop detection (chapter 18)."""
import json
import time
from collections import deque
from pathlib import Path

PRICES = json.loads((Path(__file__).parent / "prices.json").read_text(encoding="utf-8"))


def call_cost(model: str, usage, prices: dict = PRICES) -> float:
    """Cost in dollars of an Anthropic response, from its usage object.

    Thinking tokens are already included in output_tokens."""
    p = prices[model]
    cache_read = getattr(usage, "cache_read_input_tokens", 0) or 0
    cache_write = getattr(usage, "cache_creation_input_tokens", 0) or 0
    return (usage.input_tokens * p["input"] + usage.output_tokens * p["output"]
            + cache_read * p["cache_read"] + cache_write * p["cache_write"]) / 1_000_000


class UsageLog:
    """One JSON line per model call, with its cost. Lets you add up by day, task or model."""
    def __init__(self, path: str | Path = "usage.jsonl", cap_usd: float | None = None):
        self.path, self.cap_usd, self.spent = Path(path), cap_usd, 0.0

    def record(self, task: str, model: str, usage, prices: dict = PRICES) -> float:
        cost = call_cost(model, usage, prices)
        self.spent += cost
        with self.path.open("a", encoding="utf-8") as f:
            f.write(json.dumps({
                "t": time.strftime("%Y-%m-%dT%H:%M:%S"), "task": task, "model": model,
                "input": usage.input_tokens, "output": usage.output_tokens,
                "cache_read": getattr(usage, "cache_read_input_tokens", 0) or 0,
                "cache_write": getattr(usage, "cache_creation_input_tokens", 0) or 0,
                "usd": round(cost, 6)}) + "\n")
        return cost

    def exceeded(self) -> bool:
        return self.cap_usd is not None and self.spent >= self.cap_usd


def daily_summary(path: str | Path = "usage.jsonl") -> dict[str, float]:
    total: dict[str, float] = {}
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        r = json.loads(line)
        total[r["t"][:10]] = round(total.get(r["t"][:10], 0) + r["usd"], 6)
    return total


class RepetitionDetector:
    """Warns if the agent asks for the same tool with the same arguments several times in a row."""
    def __init__(self, limit: int = 3):
        self.last: deque[str] = deque(maxlen=limit)

    def repeated(self, tool: str, arguments: dict) -> bool:
        self.last.append(tool + json.dumps(arguments, sort_keys=True))
        return len(self.last) == self.last.maxlen and len(set(self.last)) == 1
