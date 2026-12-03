"""End-to-end test of the flow with a fake client (chapter 19). python -m pytest -q"""
import json
import sys
from pathlib import Path

from anthropic.types import CitationsWebSearchResultLocation, Message, TextBlock, Usage

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "chapters" / "16-evaluation"))
from fake_client import FakeMessages  # noqa: E402

import agent  # noqa: E402


def m(content, stop="end_turn"):
    return Message(id="x", type="message", role="assistant", model="m", content=content, stop_reason=stop,
                   stop_sequence=None, usage=Usage(input_tokens=10, output_tokens=10))


def citation(url, text):
    return CitationsWebSearchResultLocation(type="web_search_result_location", url=url, title=url,
                                            cited_text=text, encrypted_index="x")


def test_full_flow(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("MODEL_FAST", "f")
    monkeypatch.setenv("MODEL_STRONG", "s")
    responses = [
        m([TextBlock(type="text", text=json.dumps({"subquestions": ["When was MCP released?"]}))]),
        m([TextBlock(type="text", text="Pause")], "pause_turn"),
        m([TextBlock(type="text", text="It was released in 2024.", citations=[
            citation("https://a.org", "November 2024"), citation("https://b.org", "in 2023")])]),
        m([TextBlock(type="text", text=json.dumps({"pairs": [{"a": "E1", "b": "E2"}]}))]),
        m([TextBlock(type="text", text="# Report\nMCP was released in November 2024 [E1].")]),
    ]
    client = type("C", (), {"messages": FakeMessages(responses)})()
    report = agent.research("When was MCP published?", client=client)
    evidence = json.loads((tmp_path / "evidence.json").read_text())
    assert [e["source"] for e in evidence] == ["https://a.org", "https://b.org"]
    assert evidence[0]["contradicts"] == ["E2"]
    assert "Warning: only 2 distinct sources" in report and "## Sources" in report
    search_call = client.messages.calls[1]
    assert search_call["tools"][0]["name"] == "web_search"
    assert client.messages.calls[2]["messages"][-1]["role"] == "assistant"   # continued after pause_turn
