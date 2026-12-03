"""Comprueba si los modelos que usan tus agentes siguen activos (capítulo 22).

Uso: python revisar_modelos.py      (lee MODEL_FAST, MODEL_STRONG y OPENAI_MODEL del .env)
Devuelve código de salida 1 si algún modelo está retirado, en desuso o no existe.
"""
import os
import sys
from datetime import datetime, timezone

from dotenv import load_dotenv

load_dotenv()
AVISO_DIAS = 90


def revisar_claude(client, modelo: str) -> tuple[str, str]:
    import anthropic
    try:
        m = client.models.retrieve(modelo)
    except anthropic.NotFoundError:
        return "ERROR", "no existe o ya está retirado"
    if m.lifecycle == "active" and not m.retires_at:
        return "OK", "activo"
    if m.retires_at:
        dias = (m.retires_at - datetime.now(timezone.utc)).days
        estado = "ERROR" if m.lifecycle == "retired" or dias < AVISO_DIAS else "AVISO"
        return estado, f"{m.lifecycle}; se retira el {m.retires_at:%Y-%m-%d} (faltan {dias} días)"
    return "ERROR" if m.lifecycle == "retired" else "AVISO", m.lifecycle


def revisar_openai(client, modelo: str) -> tuple[str, str]:
    import openai
    try:
        m = client.models.retrieve(modelo)
    except openai.NotFoundError:
        return "ERROR", "no existe o ya está retirado"
    cierre = getattr(m, "shutdown_date", None)  # campo opcional: solo aparece si hay fecha anunciada
    if not cierre:
        return "OK", "sin fecha de cierre anunciada"
    fecha = datetime.fromtimestamp(cierre, timezone.utc) if isinstance(cierre, (int, float)) \
        else datetime.fromisoformat(str(cierre)).replace(tzinfo=timezone.utc)
    dias = (fecha - datetime.now(timezone.utc)).days
    return ("ERROR" if dias < AVISO_DIAS else "AVISO"), f"se cierra el {fecha:%Y-%m-%d} (faltan {dias} días)"


def main(claude=None, oai=None) -> int:
    filas = []
    for var in ("MODEL_FAST", "MODEL_STRONG"):
        if os.environ.get(var):
            if claude is None:
                from anthropic import Anthropic
                claude = Anthropic()
            filas.append((var, os.environ[var], *revisar_claude(claude, os.environ[var])))
    if os.environ.get("OPENAI_MODEL") and (oai or os.environ.get("OPENAI_API_KEY")):
        if oai is None:
            from openai import OpenAI
            oai = OpenAI()
        filas.append(("OPENAI_MODEL", os.environ["OPENAI_MODEL"], *revisar_openai(oai, os.environ["OPENAI_MODEL"])))
    for var, modelo, estado, detalle in filas:
        print(f"{estado:5} {var:13} {modelo:28} {detalle}")
    return 1 if any(f[2] != "OK" for f in filas) else 0


if __name__ == "__main__":
    sys.exit(main())
