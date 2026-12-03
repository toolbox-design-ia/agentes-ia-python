"""Prueba del agente de correo con un Gmail y un modelo simulados (capítulo 20). python -m pytest -q"""
import json
import sys
from pathlib import Path

from anthropic.types import Message, TextBlock, Usage
from googleapiclient.errors import HttpError

import agente
import estado


class _Peticion:
    def __init__(self, resultado): self.resultado = resultado
    def execute(self):
        if isinstance(self.resultado, Exception):
            raise self.resultado
        return self.resultado


class GmailFalso:
    def __init__(self, mensajes, history_404=False):
        self.mensajes, self.history_404, self.llamadas = mensajes, history_404, []
    def users(self): return self
    def getProfile(self, userId): return _Peticion({"historyId": "200"})
    def history(self): return self
    def messages(self): return self
    def drafts(self): raise AssertionError("el análisis no debe crear borradores")
    def list(self, userId, **kw):
        self.llamadas.append(("list", kw))
        if "startHistoryId" in kw:
            if self.history_404:
                return _Peticion(HttpError(type("R", (), {"status": 404, "reason": "x"})(), b"gone"))
            return _Peticion({"history": [{"messagesAdded": [{"message": {"id": i}} for i in self.mensajes]}]})
        return _Peticion({"messages": [{"id": i} for i in self.mensajes]})
    def get(self, userId, id, **kw):
        return _Peticion({"snippet": f"texto {id}", "labelIds": ["INBOX"], "payload": {"headers": [
            {"name": "From", "value": "jefa@empresa.com" if id == "m1" else "news@promo.com"},
            {"name": "Subject", "value": f"Asunto {id}"}]}})


class ModeloFalso:
    def __init__(self): self.messages = self
    def create(self, **kw):
        contenido = kw["messages"][0]["content"]
        cat = {"categoria": "urgente", "motivo": "lo pide la jefa", "accion_pendiente": "enviar cifras hoy"} \
            if "jefa" in contenido else {"categoria": "leer", "motivo": "boletín", "accion_pendiente": ""}
        return Message(id="x", type="message", role="assistant", model="m", stop_reason="end_turn",
                       stop_sequence=None, usage=Usage(input_tokens=1, output_tokens=1),
                       content=[TextBlock(type="text", text=json.dumps(cat))])


def preparar(tmp_path, monkeypatch, memoria=None):
    monkeypatch.setattr(estado, "BASE", tmp_path)
    monkeypatch.setenv("MODEL_FAST", "f")
    (tmp_path / "config.json").write_text((Path(agente.__file__).parent / "config.example.json").read_text())
    if memoria:
        (tmp_path / "memory.json").write_text(json.dumps(memoria))


def test_primera_ejecucion_completa_y_luego_incremental(tmp_path, monkeypatch):
    preparar(tmp_path, monkeypatch)
    texto = agente.ejecutar(GmailFalso(["m1", "m2"]), ModeloFalso())
    assert "2 mensajes nuevos; 1 necesitan tu atención" in texto and "enviar cifras hoy" in texto
    runs = json.loads((tmp_path / "runs.json").read_text())
    assert runs[0]["modo"] == "completa" and runs[0]["historyId"] == "200"
    gmail = GmailFalso(["m3"])
    agente.ejecutar(gmail, ModeloFalso())
    assert gmail.llamadas[0][1]["startHistoryId"] == "200"
    assert json.loads((tmp_path / "runs.json").read_text())[-1]["modo"] == "incremental"


def test_historial_caducado_vuelve_a_lectura_completa(tmp_path, monkeypatch):
    preparar(tmp_path, monkeypatch)
    estado.anotar_ejecucion({"historyId": "1"})
    agente.ejecutar(GmailFalso(["m1"], history_404=True), ModeloFalso())
    assert json.loads((tmp_path / "runs.json").read_text())[-1]["modo"] == "completa"


def test_memoria_ignora_sin_llamar_al_modelo_y_limite_deja_informe_incompleto(tmp_path, monkeypatch):
    preparar(tmp_path, monkeypatch, {"remitentes_ignorar": ["promo.com"], "remitentes_importantes": [], "notas": []})
    cfg = json.loads((tmp_path / "config.json").read_text()); cfg["max_llamadas_modelo"] = 1
    (tmp_path / "config.json").write_text(json.dumps(cfg))
    texto = agente.ejecutar(GmailFalso(["m2", "m1", "m2"]), ModeloFalso())
    assert "Informe incompleto" in texto
    runs = json.loads((tmp_path / "runs.json").read_text())
    assert runs[-1]["historyId"] is None  # no avanza si quedó incompleto


def test_borrador_solo_con_confirmacion():
    assert agente.proponer_borrador("x", "yo@ejemplo.com", confirmar=lambda _: "n") is None
