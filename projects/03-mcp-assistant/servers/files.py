"""MCP file server: reading inside a single authorized folder (chapter 21)."""
import os
from pathlib import Path

from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError
from mcp.types import ToolAnnotations

FOLDER = Path(os.environ.get("NOTES_FOLDER", "~/Documents/assistant")).expanduser().resolve()
EXTENSIONS = {".md", ".txt"}
MAX_CHARS = 20_000

mcp = MCPServer("files")


def safe_path(relative: str) -> Path:
    path = (FOLDER / relative).resolve()
    if not path.is_relative_to(FOLDER):
        raise ToolError(f"Path outside the authorized folder: {relative}")
    if path.suffix.lower() not in EXTENSIONS:
        raise ToolError(f"Only {sorted(EXTENSIONS)} files can be read")
    return path


@mcp.tool(annotations=ToolAnnotations(read_only_hint=True))
def list_files() -> str:
    """Lists the text files in the notes folder, with their size."""
    files = [p for p in sorted(FOLDER.rglob("*")) if p.suffix.lower() in EXTENSIONS]
    return "\n".join(f"{p.relative_to(FOLDER)} ({p.stat().st_size} bytes)" for p in files) or "(empty)"


@mcp.tool(annotations=ToolAnnotations(read_only_hint=True))
def read_file(path: str) -> str:
    """Returns the text of a file in the notes folder. path is relative to that folder."""
    file = safe_path(path)
    if not file.is_file():
        raise ToolError(f"Does not exist: {path}")
    text = file.read_text(encoding="utf-8", errors="replace")
    if len(text) > MAX_CHARS:
        text = text[:MAX_CHARS] + f"\n[... truncated: {len(text)} characters in total]"
    return text


if __name__ == "__main__":
    FOLDER.mkdir(parents=True, exist_ok=True)
    mcp.run()
