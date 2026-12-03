"""Runs a matrix of cases against the real agent and summarizes accuracy, tokens and time (chapter 16).

Usage: python evaluate.py cases.json      (spends tokens: every case is a real run)
"""
import json
import os
import statistics
import sys
import time
from pathlib import Path

from anthropic import Anthropic
from dotenv import load_dotenv

from traced_agent import run_agent  # adds the chapter 5 folder to sys.path
import minimal_agent  # noqa: E402
from tracing import Trace, read_trace, tools_used

load_dotenv()
SAMPLE_FOLDER = Path(__file__).resolve().parent / "sample"

JUDGE_PROMPT = """Compare an agent's answer with the reference answer.
Question: {question}
Reference: {reference}
Agent's answer: {answer}
Does the answer say the same as the reference, without adding false information? Reply only YES or NO."""


def judge(client, question: str, reference: str, answer: str) -> bool:
    r = client.messages.create(model=os.environ["MODEL_FAST"], max_tokens=1024, messages=[{
        "role": "user", "content": JUDGE_PROMPT.format(question=question, reference=reference, answer=answer)}])
    return "".join(b.text for b in r.content if b.type == "text").strip().upper().startswith("YES")


def evaluate(cases: list[dict], client, trace_path: Path) -> dict:
    results = []
    for case in cases:
        start = time.monotonic()
        answer = run_agent(case["input"], client, Trace(trace_path, case["id"]))
        seconds = time.monotonic() - start
        events = read_trace(trace_path, case["id"])
        used = tools_used(events)
        checks = {
            "tools": all(t in used for t in case.get("expected_tools", [])),
            "forbidden": not any(t in used for t in case.get("forbidden_tools", [])),
            "contains": all(s.lower() in answer.lower() for s in case.get("must_contain", [])),
        }
        if "reference" in case:
            checks["judge"] = judge(client, case["input"], case["reference"], answer)
        results.append({"id": case["id"], "ok": all(checks.values()), "checks": checks, "seconds": seconds,
                        "tokens": sum(e["input_tokens"] + e["output_tokens"] for e in events)})
    times = sorted(r["seconds"] for r in results)
    return {
        "success_rate": sum(r["ok"] for r in results) / len(results),
        "median_seconds": statistics.median(times),
        "p95_seconds": times[min(len(times) - 1, int(0.95 * len(times)))],
        "mean_tokens": statistics.mean(r["tokens"] for r in results),
        "failures": [r for r in results if not r["ok"]],
    }


if __name__ == "__main__":
    cases = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    # The agent always works on the same sample files, wherever you run the program from.
    minimal_agent.ALLOWED_FOLDER = SAMPLE_FOLDER
    report = evaluate(cases, Anthropic(), Path("evaluation_trace.jsonl"))
    print(json.dumps(report, ensure_ascii=False, indent=2))
