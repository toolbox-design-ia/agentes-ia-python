"""Agente de Claude que usa las herramientas de un servidor MCP (capítulo 9).

Uso: python agente_mcp.py "Guarda una nota sobre la reunión de hoy"
"""
import asyncio
import os
import sys

from anthropic import Anthropic
from dotenv import load_dotenv
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

load_dotenv()
SERVIDOR = StdioServerParameters(command=sys.executable, args=["servidor_notas.py"])


async def responder(peticion: str, client=None, max_steps: int = 8) -> str:
    client = client or Anthropic()
    async with stdio_client(SERVIDOR) as (lectura, escritura):
        async with ClientSession(lectura, escritura) as sesion:
            await sesion.initialize()
            # Traduce cada herramienta MCP al formato de la API de Anthropic
            herramientas = [
                {"name": h.name, "description": h.description or "", "input_schema": h.input_schema}
                for h in (await sesion.list_tools()).tools
            ]
            messages = [{"role": "user", "content": peticion}]

            for _ in range(max_steps):
                response = client.messages.create(
                    model=os.environ["MODEL_STRONG"], max_tokens=2048,
                    tools=herramientas, messages=messages,
                )
                if response.stop_reason != "tool_use":
                    return "".join(b.text for b in response.content if b.type == "text")
                messages.append({"role": "assistant", "content": response.content})
                resultados = []
                for block in response.content:
                    if block.type != "tool_use":
                        continue
                    salida = await sesion.call_tool(block.name, block.input)
                    texto = "\n".join(c.text for c in salida.content if c.type == "text")
                    resultados.append({"type": "tool_result", "tool_use_id": block.id,
                                       "content": texto, "is_error": bool(salida.is_error)})
                messages.append({"role": "user", "content": resultados})
    return "[Límite de pasos alcanzado]"


if __name__ == "__main__":
    print(asyncio.run(responder(" ".join(sys.argv[1:]) or "¿Qué notas tengo?")))
