"""Utilidades compartidas por los servidores: la base de datos SQLite."""
import os
import sqlite3
from pathlib import Path

BD = Path(os.environ.get("ASISTENTE_BD", Path(__file__).resolve().parents[1] / "asistente.db"))


def conectar(esquema: str) -> sqlite3.Connection:
    con = sqlite3.connect(BD)
    con.row_factory = sqlite3.Row
    con.executescript(esquema)
    return con
