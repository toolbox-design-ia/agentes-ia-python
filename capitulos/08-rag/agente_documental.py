"""Agente que responde con las fuentes de tus documentos (capítulo 8).

Ejecuta antes indexar.py. Uso: python agente_documental.py "tu pregunta"
"""
import os
import sys

from anthropic import Anthropic
from dotenv import load_dotenv

from busqueda import HERRAMIENTA_BUSQUEDA, buscar_en_documentos

load_dotenv()

SISTEMA = """Eres un asistente que responde a partir de los documentos del usuario,
a los que accedes con la herramienta buscar_en_documentos.
- Busca antes de responder cualquier pregunta que pueda estar en los documentos.
- Cita el archivo y la página de cada dato que uses.
- Si los documentos no contienen la respuesta, dilo. No completes con conocimiento
  propio sin avisar de que no procede de los documentos.
- Si dos documentos dicen cosas distintas, señala la diferencia.
- Responde en el idioma de la pregunta."""


def responder(pregunta: str, client=None, max_steps: int = 6) -> str:
    client = client or Anthropic()
    messages = [{"role": "user", "content": pregunta}]
    for _ in range(max_steps):
        response = client.messages.create(model=os.environ["MODEL_STRONG"], max_tokens=2048,
                                          system=SISTEMA, tools=[HERRAMIENTA_BUSQUEDA], messages=messages)
        if response.stop_reason != "tool_use":
            return "".join(b.text for b in response.content if b.type == "text")
        messages.append({"role": "assistant", "content": response.content})
        resultados = []
        for block in response.content:
            if block.type == "tool_use":
                try:
                    salida = buscar_en_documentos(**block.input)
                except Exception as e:
                    salida = f"[Error] {type(e).__name__}: {e}"
                resultados.append({"type": "tool_result", "tool_use_id": block.id, "content": salida})
        messages.append({"role": "user", "content": resultados})
    return "[Límite de pasos alcanzado]"


if __name__ == "__main__":
    print(responder(" ".join(sys.argv[1:]) or "¿De qué tratan mis documentos?"))
