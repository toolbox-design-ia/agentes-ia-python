"""The JSON answer may start with a thinking block: both programs must print only the text blocks."""
import runpy
from pathlib import Path

import pytest
import requests


class FakeResponse:
    status_code = 200
    text = ""

    def raise_for_status(self):
        pass

    def json(self):
        return {"content": [{"type": "thinking", "thinking": ""},
                            {"type": "text", "text": "An agent acts with tools."}]}


@pytest.mark.parametrize("program", ["anthropic_request.py", "http_errors.py"])
def test_prints_text_after_thinking_block(program, monkeypatch, capsys):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "test-key")
    monkeypatch.setenv("MODEL_FAST", "test-model")
    monkeypatch.setattr(requests, "post", lambda *a, **k: FakeResponse())
    runpy.run_path(str(Path(__file__).with_name(program)))
    assert "An agent acts with tools." in capsys.readouterr().out
