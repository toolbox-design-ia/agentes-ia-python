"""The answer may start with a thinking block: claude.py must print only the text blocks."""
import runpy
from pathlib import Path
from types import SimpleNamespace

import anthropic


class FakeMessages:
    def create(self, **kwargs):
        return SimpleNamespace(
            content=[SimpleNamespace(type="thinking", thinking=""),
                     SimpleNamespace(type="text", text="An agent asks for a tool.")],
            stop_reason="end_turn",
            usage=SimpleNamespace(input_tokens=10, output_tokens=20),
        )


class FakeClient:
    def __init__(self, *args, **kwargs):
        self.messages = FakeMessages()


def test_prints_text_after_thinking_block(monkeypatch, capsys):
    monkeypatch.setenv("MODEL_FAST", "test-model")
    monkeypatch.setattr(anthropic, "Anthropic", FakeClient)
    runpy.run_path(str(Path(__file__).with_name("claude.py")))
    assert "An agent asks for a tool." in capsys.readouterr().out
