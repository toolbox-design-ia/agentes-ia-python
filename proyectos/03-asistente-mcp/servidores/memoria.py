"""Servidor MCP de memoria: datos del usuario como pares clave-valor (capítulo 21)."""
from mcp.server import MCPServer
from mcp.types import ToolAnnotations

from comun import conectar

ESQUEMA = """CREATE TABLE IF NOT EXISTS recuerdos (
    clave TEXT PRIMARY KEY, valor TEXT NOT NULL, categoria TEXT NOT NULL DEFAULT 'general',
    actualizado TEXT NOT NULL DEFAULT (datetime('now')));"""

mcp = MCPServer("memoria")


@mcp.tool(annotations=ToolAnnotations(read_only_hint=False, destructive_hint=False))
def guardar_recuerdo(clave: str, valor: str, categoria: str = "general") -> str:
    """Guarda o actualiza un dato del usuario. Usa la categoría «perfil» para datos estables
    (nombre, idioma, horarios) y «general» para lo demás."""
    with conectar(ESQUEMA) as con:
        con.execute("INSERT OR REPLACE INTO recuerdos (clave, valor, categoria) VALUES (?, ?, ?)",
                    (clave, valor, categoria))
    return f"Guardado: {clave}"


@mcp.tool(annotations=ToolAnnotations(read_only_hint=True))
def buscar_recuerdos(texto: str) -> str:
    """Busca recuerdos cuya clave o valor contengan el texto."""
    with conectar(ESQUEMA) as con:
        filas = con.execute("SELECT clave, valor FROM recuerdos WHERE clave LIKE ? OR valor LIKE ?",
                            (f"%{texto}%", f"%{texto}%")).fetchall()
    return "\n".join(f"{f['clave']}: {f['valor']}" for f in filas) or "Nada encontrado."


@mcp.tool(annotations=ToolAnnotations(read_only_hint=False, destructive_hint=True))
def olvidar(clave: str) -> str:
    """Borra un recuerdo por su clave."""
    with conectar(ESQUEMA) as con:
        n = con.execute("DELETE FROM recuerdos WHERE clave = ?", (clave,)).rowcount
    return f"Borrado: {clave}" if n else f"No existe: {clave}"


@mcp.resource("memoria://perfil")
def perfil() -> str:
    """Datos estables del usuario (categoría «perfil»)."""
    with conectar(ESQUEMA) as con:
        filas = con.execute("SELECT clave, valor FROM recuerdos WHERE categoria = 'perfil'").fetchall()
    return "\n".join(f"{f['clave']}: {f['valor']}" for f in filas) or "(perfil vacío)"


if __name__ == "__main__":
    mcp.run()
