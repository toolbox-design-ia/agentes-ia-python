"""Tests for the email agent with a fake Gmail and a fake model (chapter 20). python -m pytest -q"""
import json
from pathlib import Path

from anthropic.types import Message, TextBlock, Usage
from googleapiclient.errors import HttpError

import agent
import state


class _Request:
    def __init__(self, result): self.result = result
    def execute(self):
        if isinstance(self.result, Exception):
            raise self.result
        return self.result


class FakeGmail:
    def __init__(self, messages, history_404=False):
        self.messages_ids, self.history_404, self.calls = messages, history_404, []
    def users(self): return self
    def getProfile(self, userId): return _Request({"historyId": "200"})
    def history(self): return self
    def messages(self): return self
    def drafts(self): raise AssertionError("the analysis must not create drafts")
    def list(self, userId, **kw):
        self.calls.append(("list", kw))
        if "startHistoryId" in kw:
            if self.history_404:
                return _Request(HttpError(type("R", (), {"status": 404, "reason": "x"})(), b"gone"))
            return _Request({"history": [{"messagesAdded": [{"message": {"id": i}} for i in self.messages_ids]}]})
        return _Request({"messages": [{"id": i} for i in self.messages_ids]})
    def get(self, userId, id, **kw):
        return _Request({"snippet": f"text {id}", "labelIds": ["INBOX"], "payload": {"headers": [
            {"name": "From", "value": "boss@company.com" if id == "m1" else "news@promo.com"},
            {"name": "Subject", "value": f"Subject {id}"}]}})


class FakeModel:
    def __init__(self): self.messages = self
    def create(self, **kw):
        content = kw["messages"][0]["content"]
        cat = {"category": "urgent", "reason": "the boss asks for it", "pending_action": "send figures today"} \
            if "boss" in content else {"category": "read", "reason": "newsletter", "pending_action": ""}
        return Message(id="x", type="message", role="assistant", model="m", stop_reason="end_turn",
                       stop_sequence=None, usage=Usage(input_tokens=1, output_tokens=1),
                       content=[TextBlock(type="text", text=json.dumps(cat))])


def prepare(tmp_path, monkeypatch, memory=None):
    monkeypatch.setattr(state, "BASE", tmp_path)
    monkeypatch.setenv("MODEL_FAST", "f")
    (tmp_path / "config.json").write_text((Path(agent.__file__).parent / "config.example.json").read_text())
    if memory:
        (tmp_path / "memory.json").write_text(json.dumps(memory))


def test_first_run_full_then_incremental(tmp_path, monkeypatch):
    prepare(tmp_path, monkeypatch)
    text = agent.run(FakeGmail(["m1", "m2"]), FakeModel())
    assert "2 new messages; 1 need your attention" in text and "send figures today" in text
    runs = json.loads((tmp_path / "runs.json").read_text())
    assert runs[0]["mode"] == "full" and runs[0]["historyId"] == "200"
    gmail = FakeGmail(["m3"])
    agent.run(gmail, FakeModel())
    assert gmail.calls[0][1]["startHistoryId"] == "200"
    assert json.loads((tmp_path / "runs.json").read_text())[-1]["mode"] == "incremental"


def test_expired_history_falls_back_to_full_read(tmp_path, monkeypatch):
    prepare(tmp_path, monkeypatch)
    state.record_run({"historyId": "1"})
    agent.run(FakeGmail(["m1"], history_404=True), FakeModel())
    assert json.loads((tmp_path / "runs.json").read_text())[-1]["mode"] == "full"


def test_memory_ignores_without_model_and_limit_leaves_incomplete_report(tmp_path, monkeypatch):
    prepare(tmp_path, monkeypatch, {"ignore_senders": ["promo.com"], "important_senders": [], "notes": []})
    cfg = json.loads((tmp_path / "config.json").read_text()); cfg["max_model_calls"] = 1
    (tmp_path / "config.json").write_text(json.dumps(cfg))
    text = agent.run(FakeGmail(["m2", "m1", "m2"]), FakeModel())
    assert "Incomplete report" in text
    runs = json.loads((tmp_path / "runs.json").read_text())
    assert runs[-1]["historyId"] is None  # does not move forward if incomplete


def test_draft_only_with_confirmation():
    assert agent.offer_draft("x", "me@example.com", confirm=lambda _: "n") is None


def test_ignored_senders_do_not_count_as_model_calls(tmp_path, monkeypatch):
    prepare(tmp_path, monkeypatch, {"ignore_senders": ["promo.com"], "important_senders": [], "notes": []})
    cfg = json.loads((tmp_path / "config.json").read_text()); cfg["max_model_calls"] = 1
    (tmp_path / "config.json").write_text(json.dumps(cfg))
    model = FakeModel()
    calls = []
    model.create = lambda **kw: calls.append(kw) or FakeModel().create(**kw)
    text = agent.run(FakeGmail(["m2", "m2", "m1"]), model)
    assert len(calls) == 1 and "Incomplete report" not in text and "3 new messages" in text
