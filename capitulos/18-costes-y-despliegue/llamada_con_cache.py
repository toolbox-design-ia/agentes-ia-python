"""Llamada con caché de prompt y reintentos configurados (capítulo 18).

Un mensaje de sistema largo y estable se cachea: las llamadas siguientes lo leen de la caché.
"""
import os
from pathlib import Path

import anthropic
from dotenv import load_dotenv

from costes import PRECIOS, RegistroUso

load_dotenv()
cliente = anthropic.Anthropic(max_retries=4, timeout=60)   # reintentos con espera creciente ante 429 y 5xx
registro = RegistroUso("uso.jsonl", tope_usd=1.0)

MANUAL = Path("manual.md").read_text(encoding="utf-8") if Path("manual.md").exists() else "(pon aquí un manual largo)"
SISTEMA = "Respondes preguntas sobre este manual interno. Cita la sección.\n\n" + MANUAL


def preguntar(pregunta: str) -> str:
    if registro.superado():
        raise RuntimeError(f"Tope de gasto alcanzado: {registro.gastado:.4f} USD")
    modelo = os.environ["MODEL_FAST"]
    r = cliente.messages.create(
        model=modelo, max_tokens=1024,
        cache_control={"type": "ephemeral"},           # caché automática del prefijo estable
        system=SISTEMA,
        messages=[{"role": "user", "content": pregunta}],
    )
    print(f"caché leída: {r.usage.cache_read_input_tokens} | escrita: {r.usage.cache_creation_input_tokens} | sin caché: {r.usage.input_tokens}")
    if modelo in PRECIOS:  # anota el coste si el modelo está en precios.json
        registro.anotar("manual", modelo, r.usage)
    return "".join(b.text for b in r.content if b.type == "text")


if __name__ == "__main__":
    for p in ["¿Cómo se reinicia el servicio?", "¿Quién aprueba los cambios?"]:
        print(preguntar(p))
