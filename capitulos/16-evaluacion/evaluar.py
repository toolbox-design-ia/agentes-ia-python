"""Ejecuta una matriz de casos contra el agente real y resume acierto, tokens y tiempo (capítulo 16).

Uso: python evaluar.py casos.json      (gasta tokens: cada caso es una ejecución real)
"""
import json
import os
import statistics
import sys
import time
from pathlib import Path

from anthropic import Anthropic
from dotenv import load_dotenv

from agente_trazado import run_agent
from traza import Traza, herramientas_usadas, leer

load_dotenv()

PROMPT_JUEZ = """Compara la respuesta de un agente con la respuesta de referencia.
Pregunta: {pregunta}
Referencia: {referencia}
Respuesta del agente: {respuesta}
¿Dice la respuesta lo mismo que la referencia, sin añadir datos falsos? Responde solo SI o NO."""


def juez(client, pregunta: str, referencia: str, respuesta: str) -> bool:
    r = client.messages.create(model=os.environ["MODEL_FAST"], max_tokens=5, messages=[{
        "role": "user", "content": PROMPT_JUEZ.format(pregunta=pregunta, referencia=referencia, respuesta=respuesta)}])
    return "".join(b.text for b in r.content if b.type == "text").strip().upper().startswith("SI")


def evaluar(casos: list[dict], client, ruta_traza: Path) -> dict:
    resultados = []
    for caso in casos:
        inicio = time.monotonic()
        respuesta = run_agent(caso["entrada"], client, Traza(ruta_traza, caso["id"]))
        segundos = time.monotonic() - inicio
        eventos = leer(ruta_traza, caso["id"])
        usadas = herramientas_usadas(eventos)
        checks = {
            "herramientas": all(h in usadas for h in caso.get("herramientas_esperadas", [])),
            "prohibidas": not any(h in usadas for h in caso.get("herramientas_prohibidas", [])),
            "contiene": all(s.lower() in respuesta.lower() for s in caso.get("debe_contener", [])),
        }
        if "referencia" in caso:
            checks["juez"] = juez(client, caso["entrada"], caso["referencia"], respuesta)
        resultados.append({"id": caso["id"], "ok": all(checks.values()), "checks": checks, "segundos": segundos,
                           "tokens": sum(e["tokens_entrada"] + e["tokens_salida"] for e in eventos)})
    tiempos = sorted(r["segundos"] for r in resultados)
    return {
        "tasa_acierto": sum(r["ok"] for r in resultados) / len(resultados),
        "segundos_mediana": statistics.median(tiempos),
        "segundos_p95": tiempos[min(len(tiempos) - 1, int(0.95 * len(tiempos)))],
        "tokens_medios": statistics.mean(r["tokens"] for r in resultados),
        "fallos": [r for r in resultados if not r["ok"]],
    }


if __name__ == "__main__":
    casos = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    informe = evaluar(casos, Anthropic(), Path("traza_evaluacion.jsonl"))
    print(json.dumps(informe, ensure_ascii=False, indent=2))
