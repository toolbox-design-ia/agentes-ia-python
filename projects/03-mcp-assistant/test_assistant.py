"""Test with the three real MCP servers and a fake model (chapter 21). python -m pytest -q"""
import asyncio
import json
import sqlite3
from contextlib import AsyncExitStack

from anthropic.types import Message, TextBlock, ToolUseBlock, Usage

from assistant import BASE, Assistant


def m(content, stop):
    return Message(id="x", type="message", role="assistant", model="m", content=content, stop_reason=stop,
                   stop_sequence=None, usage=Usage(input_tokens=1, output_tokens=1))


class FakeModel:
    def __init__(self, responses):
        self.responses, self.calls, self.messages = list(responses), [], self
    async def create(self, **kw):
        self.calls.append(kw)
        return self.responses.pop(0)


def test_flow_with_policies(tmp_path, monkeypatch):
    monkeypatch.setenv("MODEL_STRONG", "s")
    notes = tmp_path / "notes"; notes.mkdir()
    (notes / "meeting.md").write_text("Review the budget on Monday")
    (tmp_path / "secret.txt").write_text("no")
    servers = json.loads((BASE / "servers.json").read_text())
    servers["files"]["env"] = {"NOTES_FOLDER": str(notes)}
    policies = json.loads((BASE / "policies.json").read_text())
    use = lambda i, n, a: ToolUseBlock(type="tool_use", id=i, name=n, input=a)
    model = FakeModel([
        m([use("1", "files__read_file", {"path": "meeting.md"}),
           use("2", "files__read_file", {"path": "../secret.txt"})], "tool_use"),
        m([use("3", "tasks__create_task", {"title": "Review budget", "due": "2026-12-07", "priority": "high"}),
           use("4", "tasks__create_task", {"title": "Another"}),
           use("5", "tasks__delete_task", {"id": 1}),
           use("6", "tasks__create_task", {"title": "Bad", "priority": "super-urgent"})], "tool_use"),
        m([TextBlock(type="text", text="Done.")], "end_turn"),
    ])
    user_answers = iter(["y", "n", "y"])
    db = tmp_path / "assistant.db"

    async def go():
        a = Assistant(servers, policies, client=model, confirm=lambda _: next(user_answers), db=db)
        async with AsyncExitStack() as stack:
            await a.connect(stack)
            names = {t["name"] for t in a.tools}
            assert {"memory__save_memory", "tasks__create_task", "files__read_file"} <= names
            assert "weekly_review" in a.prompts and "plan for the week" in await a.prompt_text("weekly_review")
            assert 'uri="memory://profile"' in a.context
            return await a.turn([{"role": "user", "content": "Read the meeting note and create the task"}])

    assert asyncio.run(go()) == "Done."
    messages = model.calls[-1]["messages"]
    r1 = messages[2]["content"]
    assert "Review the budget on Monday" in r1[0]["content"] and not r1[0]["is_error"]
    assert r1[1]["is_error"] and "outside the authorized folder" in r1[1]["content"]
    r2 = messages[4]["content"]
    assert [x["is_error"] for x in r2] == [False, True, True, True]
    assert "denied" in r2[1]["content"] and "blocked" in r2[2]["content"]
    con = sqlite3.connect(db)
    assert [t[0] for t in con.execute("SELECT title FROM tasks")] == ["Review budget"]
    decisions = [d for (d,) in con.execute("SELECT decision FROM audit")]
    assert decisions == ["allowed", "allowed", "approved", "denied", "blocked", "approved"]
    assert con.execute("SELECT error FROM audit").fetchall()[-1] == (1,)  # invalid priority rejected by the schema
