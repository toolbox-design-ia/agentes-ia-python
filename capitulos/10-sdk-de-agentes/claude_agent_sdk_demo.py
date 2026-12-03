"""Agente con el Claude Agent SDK: herramientas de Claude Code más una propia (capítulo 10).

Uso: python claude_agent_sdk_demo.py
Necesita ANTHROPIC_API_KEY en .env.
"""
import asyncio
import os
from typing import Any

from claude_agent_sdk import ClaudeAgentOptions, create_sdk_mcp_server, query, tool
from dotenv import load_dotenv

load_dotenv()


@tool("contar_palabras", "Cuenta las palabras de un texto.", {"texto": str})
async def contar_palabras(args: dict[str, Any]) -> dict[str, Any]:
    n = len(args["texto"].split())
    return {"content": [{"type": "text", "text": f"{n} palabras"}]}


utilidades = create_sdk_mcp_server(name="utilidades", version="1.0.0", tools=[contar_palabras])

opciones = ClaudeAgentOptions(
    model=os.environ["MODEL_STRONG"],
    system_prompt="Eres un asistente que revisa los textos de esta carpeta. No modificas archivos.",
    cwd=".",
    mcp_servers={"utilidades": utilidades},
    allowed_tools=["Read", "Glob", "mcp__utilidades__contar_palabras"],
    disallowed_tools=["Write", "Edit", "Bash"],
    max_turns=10,
)


async def main() -> None:
    async for mensaje in query(prompt="¿Cuántas palabras tiene README.md?", options=opciones):
        print(mensaje)


if __name__ == "__main__":
    asyncio.run(main())
