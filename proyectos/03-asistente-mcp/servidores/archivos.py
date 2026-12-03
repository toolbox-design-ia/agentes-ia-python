"""Servidor MCP de archivos: lectura dentro de una única carpeta autorizada (capítulo 21)."""
import os
from pathlib import Path

from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError
from mcp.types import ToolAnnotations

CARPETA = Path(os.environ.get("CARPETA_NOTAS", "~/Documentos/asistente")).expanduser().resolve()
EXTENSIONES = {".md", ".txt"}
MAX_CARACTERES = 20_000

mcp = MCPServer("archivos")


def ruta_segura(relativa: str) -> Path:
    ruta = (CARPETA / relativa).resolve()
    if not ruta.is_relative_to(CARPETA):
        raise ToolError(f"Ruta fuera de la carpeta autorizada: {relativa}")
    if ruta.suffix.lower() not in EXTENSIONES:
        raise ToolError(f"Solo se pueden leer archivos {sorted(EXTENSIONES)}")
    return ruta


@mcp.tool(annotations=ToolAnnotations(read_only_hint=True))
def listar_archivos() -> str:
    """Lista los archivos de texto de la carpeta de notas, con su tamaño."""
    archivos = [p for p in sorted(CARPETA.rglob("*")) if p.suffix.lower() in EXTENSIONES]
    return "\n".join(f"{p.relative_to(CARPETA)} ({p.stat().st_size} bytes)" for p in archivos) or "(vacía)"


@mcp.tool(annotations=ToolAnnotations(read_only_hint=True))
def leer_archivo(ruta: str) -> str:
    """Devuelve el texto de un archivo de la carpeta de notas. ruta es relativa a esa carpeta."""
    archivo = ruta_segura(ruta)
    if not archivo.is_file():
        raise ToolError(f"No existe: {ruta}")
    texto = archivo.read_text(encoding="utf-8", errors="replace")
    if len(texto) > MAX_CARACTERES:
        texto = texto[:MAX_CARACTERES] + f"\n[… recortado: {len(texto)} caracteres en total]"
    return texto


if __name__ == "__main__":
    CARPETA.mkdir(parents=True, exist_ok=True)
    mcp.run()
