"""MCP task server (chapter 21)."""
from datetime import date
from typing import Literal

from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError
from mcp.types import ToolAnnotations

from common import connect

SCHEMA = """CREATE TABLE IF NOT EXISTS tasks (
    id INTEGER PRIMARY KEY, title TEXT NOT NULL, due TEXT, priority TEXT NOT NULL DEFAULT 'medium',
    notes TEXT NOT NULL DEFAULT '', done INTEGER NOT NULL DEFAULT 0,
    created TEXT NOT NULL DEFAULT (datetime('now')));"""

mcp = MCPServer("tasks")


def _listing(rows) -> str:
    return "\n".join(f"[{r['id']}] {r['title']} (due: {r['due'] or '-'}, priority: {r['priority']})"
                     for r in rows) or "(none)"


@mcp.tool(annotations=ToolAnnotations(read_only_hint=False, destructive_hint=False))
def create_task(title: str, due: str | None = None,
                priority: Literal["low", "medium", "high"] = "medium", notes: str = "") -> str:
    """Creates a task. due is a YYYY-MM-DD date."""
    try:
        due and date.fromisoformat(due)
    except ValueError:
        raise ToolError(f"Invalid date: {due}. Use YYYY-MM-DD.")
    with connect(SCHEMA) as con:
        id_ = con.execute("INSERT INTO tasks (title, due, priority, notes) VALUES (?, ?, ?, ?)",
                          (title, due, priority, notes)).lastrowid
    return f"Task {id_} created: {title}"


@mcp.tool(annotations=ToolAnnotations(read_only_hint=False, destructive_hint=False))
def complete_task(id: int) -> str:
    """Marks a task as done."""
    with connect(SCHEMA) as con:
        n = con.execute("UPDATE tasks SET done = 1 WHERE id = ?", (id,)).rowcount
    return f"Task {id} completed" if n else f"Task {id} does not exist"


@mcp.tool(annotations=ToolAnnotations(read_only_hint=False, destructive_hint=True))
def delete_task(id: int) -> str:
    """Deletes a task permanently."""
    with connect(SCHEMA) as con:
        n = con.execute("DELETE FROM tasks WHERE id = ?", (id,)).rowcount
    return f"Task {id} deleted" if n else f"Task {id} does not exist"


@mcp.tool(annotations=ToolAnnotations(read_only_hint=True))
def list_tasks(include_done: bool = False) -> str:
    """Lists the tasks, by due date."""
    with connect(SCHEMA) as con:
        rows = con.execute("SELECT * FROM tasks WHERE done = 0 OR ? ORDER BY due IS NULL, due",
                           (include_done,)).fetchall()
    return _listing(rows)


@mcp.resource("tasks://today")
def due_today() -> str:
    """Pending tasks due today or overdue."""
    with connect(SCHEMA) as con:
        rows = con.execute("SELECT * FROM tasks WHERE done = 0 AND due <= ? ORDER BY due",
                           (date.today().isoformat(),)).fetchall()
    return _listing(rows)


@mcp.prompt()
def weekly_review() -> str:
    """Weekly review of tasks and priorities."""
    return ("Do a weekly review: list the pending and overdue tasks, point out the ones that have been "
            "open for more than two weeks and suggest a plan for the week ordered by priority. "
            "Do not complete or delete any task without asking me.")


if __name__ == "__main__":
    mcp.run()
