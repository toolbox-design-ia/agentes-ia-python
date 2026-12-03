"""Prueba con los tres servidores MCP reales y un modelo simulado (capítulo 21). python -m pytest -q"""
import asyncio
import json
import sqlite3
from contextlib import AsyncExitStack
from pathlib import Path

from anthropic.types import Message, TextBlock, ToolUseBlock, Usage

from asistente import BASE, Asistente


def m(contenido, stop):
    return Message(id="x", type="message", role="assistant", model="m", content=contenido, stop_reason=stop,
                   stop_sequence=None, usage=Usage(input_tokens=1, output_tokens=1))


class ModeloFalso:
    def __init__(self, respuestas):
        self.respuestas, self.llamadas, self.messages = list(respuestas), [], self
    async def create(self, **kw):
        self.llamadas.append(kw)
        return self.respuestas.pop(0)


def test_flujo_con_politicas(tmp_path, monkeypatch):
    monkeypatch.setenv("MODEL_STRONG", "s")
    notas = tmp_path / "notas"; notas.mkdir()
    (notas / "reunion.md").write_text("Revisar presupuesto el lunes")
    (tmp_path / "secreto.txt").write_text("no")
    servidores = json.loads((BASE / "servidores.json").read_text())
    servidores["archivos"]["env"] = {"CARPETA_NOTAS": str(notas)}
    politicas = json.loads((BASE / "politicas.json").read_text())
    usar = lambda i, n, a: ToolUseBlock(type="tool_use", id=i, name=n, input=a)
    modelo = ModeloFalso([
        m([usar("1", "archivos__leer_archivo", {"ruta": "reunion.md"}),
           usar("2", "archivos__leer_archivo", {"ruta": "../secreto.txt"})], "tool_use"),
        m([usar("3", "tareas__crear_tarea", {"titulo": "Revisar presupuesto", "vence": "2026-12-07",
                                             "prioridad": "alta"}),
           usar("4", "tareas__crear_tarea", {"titulo": "Otra"}),
           usar("5", "tareas__borrar_tarea", {"id": 1}),
           usar("6", "tareas__crear_tarea", {"titulo": "Mal", "prioridad": "urgentísima"})], "tool_use"),
        m([TextBlock(type="text", text="Hecho.")], "end_turn"),
    ])
    respuestas_usuario = iter(["s", "n", "s"])
    bd = tmp_path / "asistente.db"

    async def correr():
        a = Asistente(servidores, politicas, client=modelo, confirmar=lambda _: next(respuestas_usuario), bd=bd)
        async with AsyncExitStack() as pila:
            await a.conectar(pila)
            nombres = {h["name"] for h in a.herramientas}
            assert {"memoria__guardar_recuerdo", "tareas__crear_tarea", "archivos__leer_archivo"} <= nombres
            assert "revision_semanal" in a.prompts and "plan para la semana" in await a.texto_de_prompt("revision_semanal")
            assert 'uri="memoria://perfil"' in a.contexto
            return await a.turno([{"role": "user", "content": "Lee la nota de la reunión y crea la tarea"}])

    assert asyncio.run(correr()) == "Hecho."
    mensajes = modelo.llamadas[-1]["messages"]
    r1 = mensajes[2]["content"]
    assert "Revisar presupuesto el lunes" in r1[0]["content"] and not r1[0]["is_error"]
    assert r1[1]["is_error"] and "fuera de la carpeta" in r1[1]["content"]
    r2 = mensajes[4]["content"]
    assert [x["is_error"] for x in r2] == [False, True, True, True]
    assert "denegado" in r2[1]["content"] and "bloqueada" in r2[2]["content"]
    con = sqlite3.connect(bd)
    assert [t[0] for t in con.execute("SELECT titulo FROM tareas")] == ["Revisar presupuesto"]
    decisiones = [d for (d,) in con.execute("SELECT decision FROM auditoria")]
    assert decisiones == ["libre", "libre", "aprobada", "denegada", "bloqueada", "aprobada"]
    assert con.execute("SELECT error FROM auditoria").fetchall()[-1] == (1,)  # prioridad inválida rechazada por el esquema
