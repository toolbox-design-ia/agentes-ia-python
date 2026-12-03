"""History compaction (chapter 7), without API: the model client is a fake."""
from types import SimpleNamespace

import agent_with_memory as agent
from memory import load_history, open_memory, save_turn


class FakeClient:
    def __init__(self):
        self.calls = 0
        self.messages = SimpleNamespace(create=self.create)

    def create(self, **kwargs):
        self.calls += 1
        return SimpleNamespace(content=[SimpleNamespace(type="text", text="STATE: summary")])


def test_short_history_with_long_messages_is_not_summarized():
    conn, client = open_memory(":memory:"), FakeClient()
    save_turn(conn, "s", "q" * 15_000, "a" * 15_000)
    history = load_history(conn, "s")
    assert agent.compact_if_needed(client, conn, "s", history) == history
    assert client.calls == 0


def test_long_history_keeps_recent_turns_after_summary():
    conn, client = open_memory(":memory:"), FakeClient()
    for i in range(6):
        save_turn(conn, "s", f"q{i} " + "x" * 3_000, f"a{i} " + "y" * 3_000)
    new = agent.compact_if_needed(client, conn, "s", load_history(conn, "s"))
    assert client.calls == 1
    assert len(new) == 2 + agent.RECENT_TURNS
    assert [m["role"] for m in new] == ["user", "assistant"] * (len(new) // 2)
    assert load_history(conn, "s") == new
