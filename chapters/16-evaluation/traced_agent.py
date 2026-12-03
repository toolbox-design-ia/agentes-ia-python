"""The chapter 5 agent with a trace of every step (chapter 16)."""
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "05-agent-loop"))
from minimal_agent import SYSTEM_PROMPT, TOOLS, run_tool  # noqa: E402

from tracing import Trace  # noqa: E402


def run_agent(request: str, client, trace: Trace, max_steps: int = 10) -> str:
    messages = [{"role": "user", "content": request}]
    for _ in range(max_steps):
        response = client.messages.create(model=os.environ["MODEL_STRONG"], max_tokens=4096,
                                          system=SYSTEM_PROMPT, tools=TOOLS, messages=messages)
        trace.event("model", response.stop_reason, input_tokens=response.usage.input_tokens,
                    output_tokens=response.usage.output_tokens)
        if response.stop_reason == "end_turn":
            text = "".join(b.text for b in response.content if b.type == "text")
            trace.event("final", "answer", output=text)
            return text
        if response.stop_reason != "tool_use":
            trace.event("stop", response.stop_reason)
            return f"[Stopped] stop_reason={response.stop_reason}"
        messages.append({"role": "assistant", "content": response.content})
        results = []
        for block in response.content:
            if block.type == "tool_use":
                output = run_tool(block.name, block.input)
                trace.event("tool", block.name, input=block.input, output=output)
                results.append({"type": "tool_result", "tool_use_id": block.id, "content": output})
        messages.append({"role": "user", "content": results})
    trace.event("stop", "max_steps")
    return f"[Limit] {max_steps} steps without finishing"
