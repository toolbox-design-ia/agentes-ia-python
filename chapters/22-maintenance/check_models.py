"""Checks whether the models your agents use are still active (chapter 22).

Usage: python check_models.py      (reads MODEL_FAST, MODEL_STRONG and OPENAI_MODEL from .env)
Exits with code 1 if any model is retired, deprecated or does not exist.
"""
import os
import sys
from datetime import datetime, timezone

from dotenv import load_dotenv

load_dotenv()
WARNING_DAYS = 90


def check_claude(client, model: str) -> tuple[str, str]:
    import anthropic
    try:
        m = client.models.retrieve(model)
    except anthropic.NotFoundError:
        return "ERROR", "does not exist or is already retired"
    if m.lifecycle == "active" and not m.retires_at:
        return "OK", "active"
    if m.retires_at:
        days = (m.retires_at - datetime.now(timezone.utc)).days
        status = "ERROR" if m.lifecycle == "retired" or days < WARNING_DAYS else "WARN"
        return status, f"{m.lifecycle}; retires on {m.retires_at:%Y-%m-%d} ({days} days left)"
    return "ERROR" if m.lifecycle == "retired" else "WARN", m.lifecycle


def check_openai(client, model: str) -> tuple[str, str]:
    import openai
    try:
        m = client.models.retrieve(model)
    except openai.NotFoundError:
        return "ERROR", "does not exist or is already retired"
    shutdown = getattr(m, "shutdown_date", None)  # optional field: only present if a date has been announced
    if not shutdown:
        return "OK", "no shutdown date announced"
    date = datetime.fromtimestamp(shutdown, timezone.utc) if isinstance(shutdown, (int, float)) \
        else datetime.fromisoformat(str(shutdown)).replace(tzinfo=timezone.utc)
    days = (date - datetime.now(timezone.utc)).days
    return ("ERROR" if days < WARNING_DAYS else "WARN"), f"shuts down on {date:%Y-%m-%d} ({days} days left)"


def main(claude=None, oai=None) -> int:
    rows = []
    for var in ("MODEL_FAST", "MODEL_STRONG"):
        if os.environ.get(var):
            if claude is None:
                from anthropic import Anthropic
                claude = Anthropic()
            rows.append((var, os.environ[var], *check_claude(claude, os.environ[var])))
    if os.environ.get("OPENAI_MODEL") and (oai or os.environ.get("OPENAI_API_KEY")):
        if oai is None:
            from openai import OpenAI
            oai = OpenAI()
        rows.append(("OPENAI_MODEL", os.environ["OPENAI_MODEL"], *check_openai(oai, os.environ["OPENAI_MODEL"])))
    for var, model, status, detail in rows:
        print(f"{status:5} {var:13} {model:28} {detail}")
    return 1 if any(r[2] != "OK" for r in rows) else 0


if __name__ == "__main__":
    sys.exit(main())
