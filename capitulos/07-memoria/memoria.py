"""Memoria persistente del agente en SQLite (capítulo 7)."""
import sqlite3
from datetime import datetime, timezone

TIPOS = ("preferencia", "estado", "hecho", "episodio")


def abrir_memoria(ruta: str = "memoria_agente.db") -> sqlite3.Connection:
    conn = sqlite3.connect(ruta)
    conn.executescript("""
        CREATE TABLE IF NOT EXISTS recuerdos (
            id        INTEGER PRIMARY KEY AUTOINCREMENT,
            tipo      TEXT NOT NULL CHECK (tipo IN ('preferencia', 'estado', 'hecho', 'episodio')),
            clave     TEXT,
            contenido TEXT NOT NULL,
            fecha     TEXT NOT NULL,
            activo    INTEGER NOT NULL DEFAULT 1
        );
        CREATE INDEX IF NOT EXISTS idx_tipo_activo ON recuerdos (tipo, activo);

        CREATE VIRTUAL TABLE IF NOT EXISTS recuerdos_fts
            USING fts5 (contenido, content='recuerdos', content_rowid='id');
        CREATE TRIGGER IF NOT EXISTS recuerdos_ai AFTER INSERT ON recuerdos BEGIN
            INSERT INTO recuerdos_fts (rowid, contenido) VALUES (new.id, new.contenido);
        END;

        CREATE TABLE IF NOT EXISTS mensajes (
            id       INTEGER PRIMARY KEY AUTOINCREMENT,
            sesion   TEXT NOT NULL,
            rol      TEXT NOT NULL CHECK (rol IN ('user', 'assistant')),
            texto    TEXT NOT NULL
        );
    """)
    return conn


def guardar_recuerdo(conn, tipo: str, contenido: str, clave: str | None = None) -> str:
    """Guarda un recuerdo. Si lleva clave, desactiva el anterior con la misma clave."""
    if tipo not in TIPOS:
        raise ValueError(f"tipo debe ser uno de {TIPOS}")
    if clave:
        conn.execute("UPDATE recuerdos SET activo = 0 WHERE clave = ? AND activo = 1", (clave,))
    conn.execute(
        "INSERT INTO recuerdos (tipo, clave, contenido, fecha) VALUES (?, ?, ?, ?)",
        (tipo, clave, contenido, datetime.now(timezone.utc).isoformat(timespec="seconds")),
    )
    conn.commit()
    return f"Recuerdo guardado ({tipo}{', ' + clave if clave else ''})."


def cargar_memoria(conn, tipos=("preferencia", "estado", "hecho")) -> str:
    """Devuelve los recuerdos activos de esos tipos como texto para el mensaje de sistema."""
    marcas = ",".join("?" * len(tipos))
    filas = conn.execute(
        f"SELECT tipo, clave, contenido, substr(fecha, 1, 10) FROM recuerdos "
        f"WHERE tipo IN ({marcas}) AND activo = 1 ORDER BY tipo, id",
        tipos,
    ).fetchall()
    if not filas:
        return ""
    lineas = [f"[{tipo}] {clave + ': ' if clave else ''}{contenido} (desde {fecha})"
              for tipo, clave, contenido, fecha in filas]
    return "Lo que sabes de sesiones anteriores:\n" + "\n".join(lineas)


def buscar_recuerdos(conn, consulta: str, limite: int = 5) -> list[str]:
    """Búsqueda por palabras con FTS5, solo entre recuerdos activos."""
    filas = conn.execute(
        "SELECT r.contenido FROM recuerdos_fts f JOIN recuerdos r ON r.id = f.rowid "
        "WHERE recuerdos_fts MATCH ? AND r.activo = 1 ORDER BY rank LIMIT ?",
        (consulta, limite),
    ).fetchall()
    return [contenido for (contenido,) in filas]


def desactivar_estados_antiguos(conn, dias: int = 30) -> int:
    """Desactiva los recuerdos de estado sin cambios en los últimos 'dias'."""
    cursor = conn.execute(
        "UPDATE recuerdos SET activo = 0 WHERE tipo = 'estado' AND activo = 1 "
        "AND datetime(fecha) < datetime('now', ?)",
        (f"-{dias} days",),
    )
    conn.commit()
    return cursor.rowcount


def cargar_historial(conn, sesion: str) -> list[dict]:
    filas = conn.execute("SELECT rol, texto FROM mensajes WHERE sesion = ? ORDER BY id", (sesion,)).fetchall()
    return [{"role": rol, "content": texto} for rol, texto in filas]


def guardar_turno(conn, sesion: str, pregunta: str, respuesta: str) -> None:
    conn.executemany(
        "INSERT INTO mensajes (sesion, rol, texto) VALUES (?, ?, ?)",
        [(sesion, "user", pregunta), (sesion, "assistant", respuesta)],
    )
    conn.commit()


def reemplazar_historial(conn, sesion: str, historial: list[dict]) -> None:
    conn.execute("DELETE FROM mensajes WHERE sesion = ?", (sesion,))
    conn.executemany(
        "INSERT INTO mensajes (sesion, rol, texto) VALUES (?, ?, ?)",
        [(sesion, m["role"], m["content"]) for m in historial],
    )
    conn.commit()
