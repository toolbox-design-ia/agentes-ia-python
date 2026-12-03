"""Pruebas de revisar_modelos.py con clientes simulados. python -m pytest -q"""
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace

import anthropic
import httpx

import revisar_modelos as rm


class Modelos:
    def __init__(self, datos): self.datos = datos
    def retrieve(self, modelo):
        if modelo not in self.datos:
            req = httpx.Request("GET", "https://x")
            raise anthropic.NotFoundError("no", response=httpx.Response(404, request=req), body=None)
        return self.datos[modelo]


def test_estados(monkeypatch, capsys):
    pronto = datetime.now(timezone.utc) + timedelta(days=30)
    lejos = datetime.now(timezone.utc) + timedelta(days=200)
    claude = SimpleNamespace(models=Modelos({
        "activo": SimpleNamespace(lifecycle="active", retires_at=None),
        "pronto": SimpleNamespace(lifecycle="deprecated", retires_at=pronto),
        "lejos": SimpleNamespace(lifecycle="deprecated", retires_at=lejos)}))
    assert rm.revisar_claude(claude, "activo")[0] == "OK"
    assert rm.revisar_claude(claude, "pronto")[0] == "ERROR"
    assert rm.revisar_claude(claude, "lejos")[0] == "AVISO"
    assert rm.revisar_claude(claude, "borrado") == ("ERROR", "no existe o ya está retirado")
    monkeypatch.setenv("MODEL_FAST", "activo")
    monkeypatch.setenv("MODEL_STRONG", "lejos")
    monkeypatch.delenv("OPENAI_MODEL", raising=False)
    assert rm.main(claude=claude) == 1
    assert "se retira el" in capsys.readouterr().out


def test_openai_shutdown_date():
    fecha = int((datetime.now(timezone.utc) + timedelta(days=10)).timestamp())
    oai = SimpleNamespace(models=SimpleNamespace(retrieve=lambda m: SimpleNamespace(id=m, shutdown_date=fecha)))
    assert rm.revisar_openai(oai, "x")[0] == "ERROR"
    oai = SimpleNamespace(models=SimpleNamespace(retrieve=lambda m: SimpleNamespace(id=m)))
    assert rm.revisar_openai(oai, "x")[0] == "OK"
