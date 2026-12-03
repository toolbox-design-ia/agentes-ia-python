"""Minimal MCP server with tools and a resource (chapter 9).

The client (or Claude Code) starts it as a child process and talks to it over stdio.
"""
import re
from datetime import date
from pathlib import Path

from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError

FOLDER = Path(__file__).parent / "notes"
FOLDER.mkdir(exist_ok=True)

mcp = MCPServer("notes")


@mcp.tool()
def create_note(title: str, text: str) -> str:
    """Saves a text note with a title. Returns the name of the file created."""
    clean = re.sub(r"[^\w-]+", "-", title.lower()).strip("-") or "note"  # no slashes or dots
    name = f"{date.today()}-{clean}.md"
    if (FOLDER / name).exists():
        # ToolError sends this message to the client; any other exception arrives without it.
        raise ToolError(f"A note named {name} already exists. Use a different title.")
    (FOLDER / name).write_text(f"# {title}\n\n{text}\n", encoding="utf-8")
    return f"Note saved as {name}"


@mcp.tool()
def search_notes(word: str) -> str:
    """Searches all notes for a word and returns the files that contain it with the matching line."""
    found = []
    for file in sorted(FOLDER.glob("*.md")):
        for line in file.read_text(encoding="utf-8").splitlines():
            if word.lower() in line.lower():
                found.append(f"{file.name}: {line.strip()}")
    return "\n".join(found) or f"No note contains '{word}'."


@mcp.resource("notes://index")
def index() -> str:
    """List of all saved notes."""
    return "\n".join(p.name for p in sorted(FOLDER.glob("*.md"))) or "(no notes)"


if __name__ == "__main__":
    mcp.run()
