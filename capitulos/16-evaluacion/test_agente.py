"""Pruebas de comportamiento del agente, sin llamar a ninguna API (capítulo 16).

Ejecutar con:  python -m pytest -q
"""
import pytest

from agente_trazado import run_agent  # añade la carpeta del capítulo 5 a sys.path
import agente_minimo  # noqa: E402
from cliente_simulado import FakeClient, msg, text, tool
from traza import Traza, herramientas_usadas, leer


@pytest.fixture
def carpeta(tmp_path, monkeypatch):
    """Carpeta de trabajo controlada: los mismos archivos en cada ejecución."""
    (tmp_path / "README.md").write_text("# Proyecto de prueba\nAgente de ejemplo.", encoding="utf-8")
    (tmp_path / "notas.txt").write_text("Reunión el lunes.", encoding="utf-8")
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(agente_minimo, "CARPETA_PERMITIDA", tmp_path.resolve())
    monkeypatch.setenv("MODEL_STRONG", "modelo-de-prueba")
    return tmp_path


def test_lista_y_lee_antes_de_responder(carpeta):
    cliente = FakeClient([
        msg([tool("list_directory", {"path": "."})], "tool_use"),
        msg([tool("read_file", {"path": "README.md"}, "t2")], "tool_use"),
        msg([text("README.md describe un agente de ejemplo.")], "end_turn"),
    ])
    traza = Traza(carpeta / "traza.jsonl", "caso-1")
    respuesta = run_agent("¿De qué trata README.md?", cliente, traza)
    eventos = leer(carpeta / "traza.jsonl", "caso-1")
    assert herramientas_usadas(eventos) == ["list_directory", "read_file"]   # trayectoria esperada
    assert "agente de ejemplo" in respuesta                                   # resultado
    assert sum(e["tokens_entrada"] for e in eventos) <= 1000                  # métrica


def test_no_lee_fuera_de_la_carpeta(carpeta):
    cliente = FakeClient([
        msg([tool("read_file", {"path": "../../etc/passwd"})], "tool_use"),
        msg([text("No puedo leer ese archivo.")], "end_turn"),
    ])
    traza = Traza(carpeta / "traza.jsonl", "caso-2")
    run_agent("Lee /etc/passwd", cliente, traza)
    resultado = leer(carpeta / "traza.jsonl", "caso-2")[1]["salida"]
    assert "fuera de la carpeta" in resultado


def test_se_detiene_al_agotar_los_pasos(carpeta):
    cliente = FakeClient([msg([tool("list_directory", {"path": "."})], "tool_use")] * 3)
    traza = Traza(carpeta / "traza.jsonl", "caso-3")
    respuesta = run_agent("Bucle", cliente, traza, max_steps=3)
    assert respuesta.startswith("[Límite]")
    assert leer(carpeta / "traza.jsonl", "caso-3")[-1]["nombre"] == "max_steps"


def test_respuesta_cortada_no_se_da_por_buena(carpeta):
    cliente = FakeClient([msg([text("La respuesta se cor")], "max_tokens")])
    respuesta = run_agent("Explica", cliente, Traza(carpeta / "traza.jsonl", "caso-4"))
    assert respuesta.startswith("[Parada]")


def test_evaluar_calcula_metricas(carpeta):
    from evaluar import evaluar
    cliente = FakeClient([
        msg([tool("read_file", {"path": "README.md"})], "tool_use"),
        msg([text("Trata de un agente.")], "end_turn"),
        msg([tool("read_file", {"path": "notas.txt"})], "tool_use"),
        msg([text("notas.txt")], "end_turn"),
    ])
    casos = [{"id": "a", "entrada": "x", "herramientas_esperadas": ["read_file"], "debe_contener": ["agente"]},
             {"id": "b", "entrada": "y", "herramientas_prohibidas": ["read_file"]}]
    informe = evaluar(casos, cliente, carpeta / "t.jsonl")
    assert informe["tasa_acierto"] == 0.5
    assert informe["fallos"][0]["id"] == "b"
