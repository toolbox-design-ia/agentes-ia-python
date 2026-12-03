"""Plan with state, dependencies, budget and stop conditions (chapter 14)."""
import json
import os
import time
from dataclasses import asdict, dataclass, field

STATUSES = ("pending", "in_progress", "blocked", "done", "dropped")


@dataclass
class Step:
    id: str
    action: str            # verb and object: "extract the license of each framework"
    tool: str              # "web_search", "read_document", "none"...
    output: str            # what must exist when it finishes
    done_when: str         # checkable condition that marks it as done
    model: str = "fast"    # "fast" or "strong": maps to MODEL_FAST / MODEL_STRONG
    depends_on: list[str] = field(default_factory=list)
    status: str = "pending"
    note: str = ""


@dataclass
class Budget:
    max_steps: int = 20
    max_tokens: int = 200_000
    max_seconds: int = 600
    max_consecutive_errors: int = 3
    warning_fraction: float = 0.7   # warn after spending 70 % without reaching half of the plan


@dataclass
class Plan:
    goal: str
    steps: list[Step]
    budget: Budget = field(default_factory=Budget)
    tokens: int = 0
    executed: int = 0
    consecutive_errors: int = 0
    start: float = field(default_factory=time.monotonic)

    def step(self, id_: str) -> Step:
        return next(s for s in self.steps if s.id == id_)

    def runnable(self) -> list[Step]:
        """Pending steps whose dependencies are done or dropped."""
        closed = {s.id for s in self.steps if s.status in ("done", "dropped")}
        return [s for s in self.steps if s.status == "pending" and set(s.depends_on) <= closed]

    def mark(self, id_: str, status: str, note: str = "") -> None:
        if status not in STATUSES:
            raise ValueError(f"invalid status: {status}")
        s = self.step(id_)
        s.status, s.note = status, note or s.note
        if status in ("done", "blocked"):
            self.executed += 1
            self.consecutive_errors = self.consecutive_errors + 1 if status == "blocked" else 0

    def progress(self) -> float:
        useful = [s for s in self.steps if s.status != "dropped"]
        return sum(s.status == "done" for s in useful) / max(len(useful), 1)

    def stop_reason(self) -> str | None:
        """Checked in code, not in the prompt: called after every step."""
        b = self.budget
        if all(s.status in ("done", "dropped") for s in self.steps):
            return "plan completed"
        if self.consecutive_errors >= b.max_consecutive_errors:
            return f"{self.consecutive_errors} blocked steps in a row"
        if self.executed >= b.max_steps:
            return "maximum number of steps reached"
        if self.tokens >= b.max_tokens:
            return "token budget exhausted"
        if time.monotonic() - self.start >= b.max_seconds:
            return "maximum time reached"
        if not self.runnable() and not any(s.status == "in_progress" for s in self.steps):
            return "no runnable step left (blocked dependencies)"
        return None

    def should_check_in(self) -> bool:
        """Check-in point: a lot has been spent and little progress has been made."""
        spent = self.tokens / self.budget.max_tokens
        return spent >= self.budget.warning_fraction and self.progress() < 0.5

    def summary(self) -> str:
        """Text sent to the model on every turn, so it does not depend on the history."""
        lines = [f"Goal: {self.goal}", f"Tokens used: {self.tokens}/{self.budget.max_tokens}"]
        lines += [f"[{s.status}] {s.id}: {s.action} -> {s.output}" + (f" ({s.note})" if s.note else "")
                  for s in self.steps]
        return "\n".join(lines)


PLAN_SCHEMA = {
    "type": "object",
    "properties": {
        "steps": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "id": {"type": "string"},
                    "action": {"type": "string"},
                    "tool": {"type": "string"},
                    "output": {"type": "string"},
                    "done_when": {"type": "string"},
                    "model": {"type": "string", "enum": ["fast", "strong"]},
                    "depends_on": {"type": "array", "items": {"type": "string"}},
                },
                "required": ["id", "action", "tool", "output", "done_when", "model", "depends_on"],
                "additionalProperties": False,
            },
        }
    },
    "required": ["steps"],
    "additionalProperties": False,
}

PLAN_PROMPT = """Turn this goal into a plan of 3 to 8 steps.
Goal: {goal}
Available tools: {tools}
Each step must have a concrete action (verb and object), the tool it uses,
the output it produces, a checkable completion condition, the model (fast to
extract, classify or reformat; strong to plan, synthesize or judge) and
the ids of the steps it depends on.
Write the text fields in the language of the goal."""


def create_plan(client, goal: str, tools: list[str]) -> Plan:
    """Asks the model for the plan, with JSON output guaranteed by a schema."""
    response = client.messages.create(
        model=os.environ["MODEL_STRONG"], max_tokens=4096,
        messages=[{"role": "user", "content": PLAN_PROMPT.format(goal=goal, tools=", ".join(tools))}],
        output_config={"format": {"type": "json_schema", "schema": PLAN_SCHEMA}},
    )
    data = json.loads(next(b.text for b in response.content if b.type == "text"))
    plan = Plan(goal, [Step(**s) for s in data["steps"]])
    ids = {s.id for s in plan.steps}
    for s in plan.steps:  # the schema cannot check that the dependencies exist
        unknown = set(s.depends_on) - ids
        if unknown:
            raise ValueError(f"Step {s.id} depends on steps that do not exist: {unknown}")
    return plan


if __name__ == "__main__":
    from anthropic import Anthropic
    from dotenv import load_dotenv
    load_dotenv()
    plan = create_plan(Anthropic(), "Compare five agent frameworks: execution, providers and license",
                       ["web_search", "read_document", "none"])
    print(json.dumps([asdict(s) for s in plan.steps], ensure_ascii=False, indent=2))
