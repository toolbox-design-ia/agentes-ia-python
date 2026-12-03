"""Persistent agent memory in SQLite (chapter 7)."""
import sqlite3
from datetime import datetime, timezone

KINDS = ("preference", "state", "fact", "episode")


def open_memory(path: str = "agent_memory.db") -> sqlite3.Connection:
    conn = sqlite3.connect(path)
    conn.executescript("""
        CREATE TABLE IF NOT EXISTS memories (
            id      INTEGER PRIMARY KEY AUTOINCREMENT,
            kind    TEXT NOT NULL CHECK (kind IN ('preference', 'state', 'fact', 'episode')),
            label   TEXT,
            content TEXT NOT NULL,
            date    TEXT NOT NULL,
            active  INTEGER NOT NULL DEFAULT 1
        );
        CREATE INDEX IF NOT EXISTS idx_kind_active ON memories (kind, active);

        CREATE VIRTUAL TABLE IF NOT EXISTS memories_fts
            USING fts5 (content, content='memories', content_rowid='id');
        CREATE TRIGGER IF NOT EXISTS memories_ai AFTER INSERT ON memories BEGIN
            INSERT INTO memories_fts (rowid, content) VALUES (new.id, new.content);
        END;

        CREATE TABLE IF NOT EXISTS messages (
            id      INTEGER PRIMARY KEY AUTOINCREMENT,
            session TEXT NOT NULL,
            role    TEXT NOT NULL CHECK (role IN ('user', 'assistant')),
            text    TEXT NOT NULL
        );
    """)
    return conn


def save_memory(conn, kind: str, content: str, label: str | None = None) -> str:
    """Saves a memory. If it has a label, deactivates the previous one with the same label."""
    if kind not in KINDS:
        raise ValueError(f"kind must be one of {KINDS}")
    if label:
        conn.execute("UPDATE memories SET active = 0 WHERE label = ? AND active = 1", (label,))
    conn.execute(
        "INSERT INTO memories (kind, label, content, date) VALUES (?, ?, ?, ?)",
        (kind, label, content, datetime.now(timezone.utc).isoformat(timespec="seconds")),
    )
    conn.commit()
    return f"Memory saved ({kind}{', ' + label if label else ''})."


def load_memory(conn, kinds=("preference", "state", "fact")) -> str:
    """Returns the active memories of those kinds as text for the system prompt."""
    marks = ",".join("?" * len(kinds))
    rows = conn.execute(
        f"SELECT kind, label, content, substr(date, 1, 10) FROM memories "
        f"WHERE kind IN ({marks}) AND active = 1 ORDER BY kind, id",
        kinds,
    ).fetchall()
    if not rows:
        return ""
    lines = [f"[{kind}] {label + ': ' if label else ''}{content} (since {date})"
             for kind, label, content, date in rows]
    return "What you know from previous sessions:\n" + "\n".join(lines)


def search_memories(conn, query: str, limit: int = 5) -> list[str]:
    """Keyword search with FTS5, only among active memories."""
    rows = conn.execute(
        "SELECT m.content FROM memories_fts f JOIN memories m ON m.id = f.rowid "
        "WHERE memories_fts MATCH ? AND m.active = 1 ORDER BY rank LIMIT ?",
        (query, limit),
    ).fetchall()
    return [content for (content,) in rows]


def deactivate_old_states(conn, days: int = 30) -> int:
    """Deactivates state memories that have not changed in the last 'days'."""
    cursor = conn.execute(
        "UPDATE memories SET active = 0 WHERE kind = 'state' AND active = 1 "
        "AND datetime(date) < datetime('now', ?)",
        (f"-{days} days",),
    )
    conn.commit()
    return cursor.rowcount


def load_history(conn, session: str) -> list[dict]:
    rows = conn.execute("SELECT role, text FROM messages WHERE session = ? ORDER BY id", (session,)).fetchall()
    return [{"role": role, "content": text} for role, text in rows]


def save_turn(conn, session: str, question: str, answer: str) -> None:
    conn.executemany(
        "INSERT INTO messages (session, role, text) VALUES (?, ?, ?)",
        [(session, "user", question), (session, "assistant", answer)],
    )
    conn.commit()


def replace_history(conn, session: str, history: list[dict]) -> None:
    conn.execute("DELETE FROM messages WHERE session = ?", (session,))
    conn.executemany(
        "INSERT INTO messages (session, role, text) VALUES (?, ?, ?)",
        [(session, m["role"], m["content"]) for m in history],
    )
    conn.commit()
