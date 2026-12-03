"""Prueba del flujo completo con un cliente simulado (capítulo 19). python -m pytest -q"""
import json
import sys
from pathlib import Path

from anthropic.types import CitationsWebSearchResultLocation, Message, TextBlock, Usage

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "capitulos" / "16-evaluacion"))
from cliente_simulado import FakeMessages  # noqa: E402

import agente  # noqa: E402


def m(contenido, stop="end_turn"):
    return Message(id="x", type="message", role="assistant", model="m", content=contenido, stop_reason=stop,
                   stop_sequence=None, usage=Usage(input_tokens=10, output_tokens=10))


def cita(url, texto):
    return CitationsWebSearchResultLocation(type="web_search_result_location", url=url, title=url,
                                            cited_text=texto, encrypted_index="x")


def test_flujo_completo(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("MODEL_FAST", "f")
    monkeypatch.setenv("MODEL_STRONG", "s")
    respuestas = [
        m([TextBlock(type="text", text=json.dumps({"subpreguntas": ["¿Cuándo salió MCP?"]}))]),
        m([TextBlock(type="text", text="Pausa")], "pause_turn"),
        m([TextBlock(type="text", text="Salió en 2024.", citations=[cita("https://a.org", "noviembre de 2024"),
                                                                     cita("https://b.org", "en 2023")])]),
        m([TextBlock(type="text", text=json.dumps({"pares": [{"a": "E1", "b": "E2"}]}))]),
        m([TextBlock(type="text", text="# Informe\nMCP salió en noviembre de 2024 [E1].")]),
    ]
    cliente = type("C", (), {"messages": FakeMessages(respuestas)})()
    informe = agente.investigar("¿Cuándo se publicó MCP?", client=cliente)
    evidencias = json.loads((tmp_path / "evidencias.json").read_text())
    assert [e["fuente"] for e in evidencias] == ["https://a.org", "https://b.org"]
    assert evidencias[0]["contradice"] == ["E2"]
    assert "Aviso: solo se encontraron 2 fuentes" in informe and "## Fuentes" in informe
    llamada_busqueda = cliente.messages.calls[1]
    assert llamada_busqueda["tools"][0]["name"] == "web_search"
    assert cliente.messages.calls[2]["messages"][-1]["role"] == "assistant"   # continuó tras pause_turn
