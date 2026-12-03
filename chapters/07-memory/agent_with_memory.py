"""Agent that keeps memory between sessions and summarizes its history (chapter 7).

Usage: python agent_with_memory.py <session_id>
Type your messages; an empty line ends the session.
"""
import os
import sys

from anthropic import Anthropic
from dotenv import load_dotenv

from memory import (load_history, load_memory, open_memory,
                    replace_history, save_memory, save_turn)

load_dotenv()

MAX_HISTORY_CHARS = 20_000  # approximation: above this, the history is summarized
RECENT_TURNS = 4            # messages kept without summarizing

SYSTEM = """You are a technical assistant that helps develop Python projects.
When the user states a preference, makes a decision that affects future sessions
or changes the state of their work, save it with the save_memory tool.
Do not save what can be inferred from context or details that expire quickly.
Answer in the language the user writes in."""

MEMORY_TOOL = {
    "name": "save_memory",
    "description": (
        "Saves a piece of information for future sessions. Use it for user preferences, "
        "decisions with future effect and the state of an ongoing task. "
        "Use the same label to replace information that has changed."
    ),
    "input_schema": {
        "type": "object",
        "properties": {
            "kind": {"type": "string", "enum": ["preference", "state", "fact", "episode"]},
            "content": {"type": "string", "description": "The information in one sentence."},
            "label": {"type": "string", "description": "Short, stable name, for example package_manager."},
        },
        "required": ["kind", "content"],
        "additionalProperties": False,
    },
}

SUMMARY_PROMPT = """Summarize this work history in four sections:
STATE: which task is in progress and at which step.
DECISIONS: confirmed constraints and choices, with their reason.
DISCARDED: what was already tried and did not work.
PREFERENCES: format and style the user has asked for.
Leave out what is already closed. Be literal with file names, functions and versions.
The assistant also knew notes saved in earlier sessions, which are not shown here:
treat what it took from them as known, not as invented.
Write the summary in the language of the history.

History:
{history}"""


def summarize(client, messages: list[dict]) -> str:
    text = "\n".join(f"{m['role']}: {m['content']}" for m in messages)
    response = client.messages.create(
        model=os.environ["MODEL_STRONG"],
        max_tokens=1024,
        messages=[{"role": "user", "content": SUMMARY_PROMPT.format(history=text)}],
    )
    return "".join(b.text for b in response.content if b.type == "text")


def compact_if_needed(client, conn, session: str, history: list[dict]) -> list[dict]:
    # With RECENT_TURNS messages or fewer there is nothing older to summarize.
    if len(history) <= RECENT_TURNS or sum(len(m["content"]) for m in history) <= MAX_HISTORY_CHARS:
        return history
    old, recent = history[:-RECENT_TURNS], history[-RECENT_TURNS:]
    summary = summarize(client, old)
    new = [{"role": "user", "content": "Summary of the earlier part of this session:\n" + summary},
           {"role": "assistant", "content": "Understood, I will continue from that point."}] + recent
    replace_history(conn, session, new)
    return new


def answer(client, conn, session: str, question: str, max_steps: int = 5) -> str:
    history = compact_if_needed(client, conn, session, load_history(conn, session))
    memory = load_memory(conn)
    system = SYSTEM + ("\n\n" + memory if memory else "")
    messages = history + [{"role": "user", "content": question}]

    for _ in range(max_steps):
        response = client.messages.create(
            model=os.environ["MODEL_STRONG"], max_tokens=2048,
            system=system, tools=[MEMORY_TOOL], messages=messages,
        )
        if response.stop_reason != "tool_use":
            text = "".join(b.text for b in response.content if b.type == "text")
            save_turn(conn, session, question, text)
            return text
        messages.append({"role": "assistant", "content": response.content})
        results = []
        for block in response.content:
            if block.type == "tool_use":
                try:
                    output = save_memory(conn, **block.input)
                except Exception as e:
                    output = f"[Error] {e}"
                results.append({"type": "tool_result", "tool_use_id": block.id, "content": output})
        messages.append({"role": "user", "content": results})
    return "[Step limit reached]"


if __name__ == "__main__":
    session = sys.argv[1] if len(sys.argv) > 1 else "main"
    conn = open_memory()
    client = Anthropic()
    while question := input("> ").strip():
        print(answer(client, conn, session, question))
