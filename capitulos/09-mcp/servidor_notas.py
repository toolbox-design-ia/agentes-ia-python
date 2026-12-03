"""Servidor MCP mínimo con herramientas y un recurso (capítulo 9).

Lo arranca el cliente (o Claude Code) como proceso hijo y habla con él por stdio.
"""
import re
from datetime import date
from pathlib import Path

from mcp.server import MCPServer

CARPETA = Path(__file__).parent / "notas"
CARPETA.mkdir(exist_ok=True)

mcp = MCPServer("notas")


@mcp.tool()
def crear_nota(titulo: str, texto: str) -> str:
    """Guarda una nota de texto con un título. Devuelve el nombre del archivo creado."""
    limpio = re.sub(r"[^\w-]+", "-", titulo.lower()).strip("-") or "nota"  # sin barras ni puntos
    nombre = f"{date.today()}-{limpio}.md"
    (CARPETA / nombre).write_text(f"# {titulo}\n\n{texto}\n", encoding="utf-8")
    return f"Nota guardada en {nombre}"


@mcp.tool()
def buscar_notas(palabra: str) -> str:
    """Busca una palabra en todas las notas y devuelve los archivos que la contienen con la línea donde aparece."""
    encontradas = []
    for archivo in sorted(CARPETA.glob("*.md")):
        for linea in archivo.read_text(encoding="utf-8").splitlines():
            if palabra.lower() in linea.lower():
                encontradas.append(f"{archivo.name}: {linea.strip()}")
    return "\n".join(encontradas) or f"Ninguna nota contiene «{palabra}»."


@mcp.resource("notas://indice")
def indice() -> str:
    """Lista de todas las notas guardadas."""
    return "\n".join(p.name for p in sorted(CARPETA.glob("*.md"))) or "(sin notas)"


if __name__ == "__main__":
    mcp.run()
