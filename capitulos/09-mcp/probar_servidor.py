"""Conecta con servidor_notas.py, lista sus capacidades y llama a una herramienta (capítulo 9)."""
import asyncio
import sys

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

PARAMETROS = StdioServerParameters(command=sys.executable, args=["servidor_notas.py"])


async def main() -> None:
    async with stdio_client(PARAMETROS) as (lectura, escritura):
        async with ClientSession(lectura, escritura) as sesion:
            await sesion.initialize()
            herramientas = await sesion.list_tools()
            for h in herramientas.tools:
                print(f"- {h.name}: {h.description}")
            resultado = await sesion.call_tool("crear_nota", {"titulo": "Prueba MCP", "texto": "Primera nota."})
            print(resultado.content[0].text)
            recurso = await sesion.read_resource("notas://indice")
            print(recurso.contents[0].text)


asyncio.run(main())
