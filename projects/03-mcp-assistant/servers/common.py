"""Shared by the servers: the SQLite database."""
import os
import sqlite3
from pathlib import Path

DB = Path(os.environ.get("ASSISTANT_DB", Path(__file__).resolve().parents[1] / "assistant.db"))


def connect(schema: str) -> sqlite3.Connection:
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    con.executescript(schema)
    return con
