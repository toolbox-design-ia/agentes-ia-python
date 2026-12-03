"""Servidor MCP de tareas (capítulo 21)."""
from datetime import date
from typing import Literal

from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError
from mcp.types import ToolAnnotations

from comun import conectar

ESQUEMA = """CREATE TABLE IF NOT EXISTS tareas (
    id INTEGER PRIMARY KEY, titulo TEXT NOT NULL, vence TEXT, prioridad TEXT NOT NULL DEFAULT 'media',
    notas TEXT NOT NULL DEFAULT '', hecha INTEGER NOT NULL DEFAULT 0,
    creada TEXT NOT NULL DEFAULT (datetime('now')));"""

mcp = MCPServer("tareas")


def _lista(filas) -> str:
    return "\n".join(f"[{f['id']}] {f['titulo']} (vence: {f['vence'] or '—'}, prioridad: {f['prioridad']})"
                     for f in filas) or "(ninguna)"


@mcp.tool(annotations=ToolAnnotations(read_only_hint=False, destructive_hint=False))
def crear_tarea(titulo: str, vence: str | None = None,
                prioridad: Literal["baja", "media", "alta"] = "media", notas: str = "") -> str:
    """Crea una tarea. vence es una fecha AAAA-MM-DD."""
    try:
        vence and date.fromisoformat(vence)
    except ValueError:
        raise ToolError(f"Fecha no válida: {vence}. Usa AAAA-MM-DD.")
    with conectar(ESQUEMA) as con:
        id_ = con.execute("INSERT INTO tareas (titulo, vence, prioridad, notas) VALUES (?, ?, ?, ?)",
                          (titulo, vence, prioridad, notas)).lastrowid
    return f"Tarea {id_} creada: {titulo}"


@mcp.tool(annotations=ToolAnnotations(read_only_hint=False, destructive_hint=False))
def completar_tarea(id: int) -> str:
    """Marca una tarea como hecha."""
    with conectar(ESQUEMA) as con:
        n = con.execute("UPDATE tareas SET hecha = 1 WHERE id = ?", (id,)).rowcount
    return f"Tarea {id} completada" if n else f"No existe la tarea {id}"


@mcp.tool(annotations=ToolAnnotations(read_only_hint=False, destructive_hint=True))
def borrar_tarea(id: int) -> str:
    """Borra una tarea definitivamente."""
    with conectar(ESQUEMA) as con:
        n = con.execute("DELETE FROM tareas WHERE id = ?", (id,)).rowcount
    return f"Tarea {id} borrada" if n else f"No existe la tarea {id}"


@mcp.tool(annotations=ToolAnnotations(read_only_hint=True))
def listar_tareas(incluir_hechas: bool = False) -> str:
    """Lista las tareas, por fecha de vencimiento."""
    with conectar(ESQUEMA) as con:
        filas = con.execute("SELECT * FROM tareas WHERE hecha = 0 OR ? ORDER BY vence IS NULL, vence",
                            (incluir_hechas,)).fetchall()
    return _lista(filas)


@mcp.resource("tareas://hoy")
def para_hoy() -> str:
    """Tareas pendientes que vencen hoy o están atrasadas."""
    with conectar(ESQUEMA) as con:
        filas = con.execute("SELECT * FROM tareas WHERE hecha = 0 AND vence <= ? ORDER BY vence",
                            (date.today().isoformat(),)).fetchall()
    return _lista(filas)


@mcp.prompt()
def revision_semanal() -> str:
    """Revisión semanal de tareas y prioridades."""
    return ("Haz una revisión semanal: lista las tareas pendientes y las atrasadas, señala las que llevan "
            "más de dos semanas abiertas y propón un plan para la semana ordenado por prioridad. "
            "No completes ni borres ninguna tarea sin preguntarme.")


if __name__ == "__main__":
    mcp.run()
