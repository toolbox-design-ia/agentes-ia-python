"""MCP memory server: user information as key-value pairs (chapter 21)."""
from mcp.server import MCPServer
from mcp.types import ToolAnnotations

from common import connect

SCHEMA = """CREATE TABLE IF NOT EXISTS memories (
    key TEXT PRIMARY KEY, value TEXT NOT NULL, category TEXT NOT NULL DEFAULT 'general',
    updated TEXT NOT NULL DEFAULT (datetime('now')));"""

mcp = MCPServer("memory")


@mcp.tool(annotations=ToolAnnotations(read_only_hint=False, destructive_hint=False))
def save_memory(key: str, value: str, category: str = "general") -> str:
    """Saves or updates a piece of user information. Use the "profile" category for stable data
    (name, language, schedule) and "general" for everything else."""
    with connect(SCHEMA) as con:
        con.execute("INSERT OR REPLACE INTO memories (key, value, category) VALUES (?, ?, ?)",
                    (key, value, category))
    return f"Saved: {key}"


@mcp.tool(annotations=ToolAnnotations(read_only_hint=True))
def search_memories(text: str) -> str:
    """Searches memories whose key or value contains the text."""
    with connect(SCHEMA) as con:
        rows = con.execute("SELECT key, value FROM memories WHERE key LIKE ? OR value LIKE ?",
                           (f"%{text}%", f"%{text}%")).fetchall()
    return "\n".join(f"{r['key']}: {r['value']}" for r in rows) or "Nothing found."


@mcp.tool(annotations=ToolAnnotations(read_only_hint=False, destructive_hint=True))
def forget(key: str) -> str:
    """Deletes a memory by its key."""
    with connect(SCHEMA) as con:
        n = con.execute("DELETE FROM memories WHERE key = ?", (key,)).rowcount
    return f"Deleted: {key}" if n else f"Does not exist: {key}"


@mcp.resource("memory://profile")
def profile() -> str:
    """Stable user information (the "profile" category)."""
    with connect(SCHEMA) as con:
        rows = con.execute("SELECT key, value FROM memories WHERE category = 'profile'").fetchall()
    return "\n".join(f"{r['key']}: {r['value']}" for r in rows) or "(empty profile)"


if __name__ == "__main__":
    mcp.run()
