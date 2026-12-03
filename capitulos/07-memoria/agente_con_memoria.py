"""Agente que conserva memoria entre sesiones y resume su historial (capítulo 7).

Uso: python agente_con_memoria.py <id_de_sesion>
Escribe tus mensajes; una línea vacía termina la sesión.
"""
import os
import sys

from anthropic import Anthropic
from dotenv import load_dotenv

from memoria import (abrir_memoria, cargar_historial, cargar_memoria,
                     guardar_recuerdo, guardar_turno, reemplazar_historial)

load_dotenv()

MAX_CARACTERES_HISTORIAL = 20_000  # aproximación: por encima, se resume
TURNOS_RECIENTES = 4               # mensajes que se conservan sin resumir

SISTEMA = """Eres un asistente técnico que ayuda a desarrollar proyectos en Python.
Cuando el usuario exprese una preferencia, tome una decisión que afecte a sesiones
futuras o cambie el estado de su trabajo, guárdalo con la herramienta guardar_recuerdo.
No guardes lo que se deduce del contexto ni detalles que caducan enseguida."""

HERRAMIENTA_MEMORIA = {
    "name": "guardar_recuerdo",
    "description": (
        "Guarda un dato para sesiones futuras. Úsala para preferencias del usuario, "
        "decisiones con efecto futuro y el estado de una tarea en curso. "
        "Usa la misma clave para sustituir un dato que ha cambiado."
    ),
    "input_schema": {
        "type": "object",
        "properties": {
            "tipo": {"type": "string", "enum": ["preferencia", "estado", "hecho", "episodio"]},
            "contenido": {"type": "string", "description": "El dato en una frase."},
            "clave": {"type": "string", "description": "Nombre corto y estable, por ejemplo gestor_paquetes."},
        },
        "required": ["tipo", "contenido"],
        "additionalProperties": False,
    },
}

PROMPT_RESUMEN = """Resume este historial de trabajo en cuatro apartados:
ESTADO: qué tarea está en curso y en qué paso.
DECISIONES: restricciones y elecciones confirmadas, con su motivo.
DESCARTADO: lo que ya se probó y no funcionó.
PREFERENCIAS: formato y estilo que ha pedido el usuario.
Omite lo que ya está cerrado. Sé literal con nombres de archivos, funciones y versiones.

Historial:
{historial}"""


def resumir(client, mensajes: list[dict]) -> str:
    texto = "\n".join(f"{m['role']}: {m['content']}" for m in mensajes)
    respuesta = client.messages.create(
        model=os.environ["MODEL_STRONG"],
        max_tokens=1024,
        messages=[{"role": "user", "content": PROMPT_RESUMEN.format(historial=texto)}],
    )
    return "".join(b.text for b in respuesta.content if b.type == "text")


def compactar_si_hace_falta(client, conn, sesion: str, historial: list[dict]) -> list[dict]:
    if sum(len(m["content"]) for m in historial) <= MAX_CARACTERES_HISTORIAL:
        return historial
    antiguos, recientes = historial[:-TURNOS_RECIENTES], historial[-TURNOS_RECIENTES:]
    resumen = resumir(client, antiguos)
    nuevo = [{"role": "user", "content": "Resumen de lo anterior en esta sesión:\n" + resumen},
             {"role": "assistant", "content": "Entendido, continúo desde ese punto."}] + recientes
    reemplazar_historial(conn, sesion, nuevo)
    return nuevo


def responder(client, conn, sesion: str, pregunta: str, max_steps: int = 5) -> str:
    historial = compactar_si_hace_falta(client, conn, sesion, cargar_historial(conn, sesion))
    memoria = cargar_memoria(conn)
    sistema = SISTEMA + ("\n\n" + memoria if memoria else "")
    messages = historial + [{"role": "user", "content": pregunta}]

    for _ in range(max_steps):
        response = client.messages.create(
            model=os.environ["MODEL_STRONG"], max_tokens=2048,
            system=sistema, tools=[HERRAMIENTA_MEMORIA], messages=messages,
        )
        if response.stop_reason != "tool_use":
            texto = "".join(b.text for b in response.content if b.type == "text")
            guardar_turno(conn, sesion, pregunta, texto)
            return texto
        messages.append({"role": "assistant", "content": response.content})
        resultados = []
        for block in response.content:
            if block.type == "tool_use":
                try:
                    salida = guardar_recuerdo(conn, **block.input)
                except Exception as e:
                    salida = f"[Error] {e}"
                resultados.append({"type": "tool_result", "tool_use_id": block.id, "content": salida})
        messages.append({"role": "user", "content": resultados})
    return "[Límite de pasos alcanzado]"


if __name__ == "__main__":
    sesion = sys.argv[1] if len(sys.argv) > 1 else "principal"
    conn = abrir_memoria()
    client = Anthropic()
    while pregunta := input("> ").strip():
        print(responder(client, conn, sesion, pregunta))
