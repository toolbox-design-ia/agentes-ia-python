"""Tests for check_models.py with fake clients. python -m pytest -q"""
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace

import anthropic
import httpx

import check_models as cm


class Models:
    def __init__(self, data): self.data = data
    def retrieve(self, model):
        if model not in self.data:
            req = httpx.Request("GET", "https://x")
            raise anthropic.NotFoundError("not found", response=httpx.Response(404, request=req), body=None)
        return self.data[model]


def test_statuses(monkeypatch, capsys):
    soon = datetime.now(timezone.utc) + timedelta(days=30)
    later = datetime.now(timezone.utc) + timedelta(days=200)
    claude = SimpleNamespace(models=Models({
        "active_model": SimpleNamespace(lifecycle="active", retires_at=None),
        "soon": SimpleNamespace(lifecycle="deprecated", retires_at=soon),
        "later": SimpleNamespace(lifecycle="deprecated", retires_at=later)}))
    assert cm.check_claude(claude, "active_model")[0] == "OK"
    assert cm.check_claude(claude, "soon")[0] == "ERROR"
    assert cm.check_claude(claude, "later")[0] == "WARN"
    assert cm.check_claude(claude, "deleted") == ("ERROR", "does not exist or is already retired")
    monkeypatch.setenv("MODEL_FAST", "active_model")
    monkeypatch.setenv("MODEL_STRONG", "later")
    monkeypatch.delenv("OPENAI_MODEL", raising=False)
    assert cm.main(claude=claude) == 1
    assert "retires on" in capsys.readouterr().out


def test_openai_shutdown_date():
    date = int((datetime.now(timezone.utc) + timedelta(days=10)).timestamp())
    oai = SimpleNamespace(models=SimpleNamespace(retrieve=lambda m: SimpleNamespace(id=m, shutdown_date=date)))
    assert cm.check_openai(oai, "x")[0] == "ERROR"
    oai = SimpleNamespace(models=SimpleNamespace(retrieve=lambda m: SimpleNamespace(id=m)))
    assert cm.check_openai(oai, "x")[0] == "OK"
