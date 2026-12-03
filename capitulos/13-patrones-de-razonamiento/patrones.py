"""Razonamiento con esfuerzo ajustable, autoconsistencia y autocrítica con salida (capítulo 13)."""
import os
from collections import Counter
from concurrent.futures import ThreadPoolExecutor

from anthropic import Anthropic
from dotenv import load_dotenv

load_dotenv()


def texto(respuesta) -> str:
    return "".join(b.text for b in respuesta.content if b.type == "text").strip()


def preguntar(client, prompt: str, esfuerzo: str | None = None, max_tokens: int = 2048) -> str:
    """Una llamada. Con 'esfuerzo' activa el razonamiento adaptativo del modelo."""
    extra = {}
    if esfuerzo:
        extra = {"thinking": {"type": "adaptive"}, "output_config": {"effort": esfuerzo}}
    respuesta = client.messages.create(
        model=os.environ["MODEL_STRONG"], max_tokens=max_tokens,
        messages=[{"role": "user", "content": prompt}], **extra,
    )
    return texto(respuesta)


def autoconsistencia(client, pregunta: str, opciones: list[str], n: int = 5) -> tuple[str, Counter]:
    """Pide n respuestas independientes en paralelo y devuelve la opción más votada."""
    prompt = (f"{pregunta}\n\nResponde solo con una de estas opciones, sin explicación: "
              + ", ".join(opciones))
    with ThreadPoolExecutor(max_workers=n) as pool:
        votos = list(pool.map(lambda _: preguntar(client, prompt, max_tokens=50), range(n)))
    recuento = Counter(v for v in votos if v in opciones)
    ganadora = recuento.most_common(1)[0][0] if recuento else "sin acuerdo"
    return ganadora, recuento


PROMPT_REVISION = """Revisa esta respuesta a la tarea.

Tarea: {tarea}
Criterios que debe cumplir:
{criterios}

Respuesta:
{respuesta}

Busca (a) una afirmación incorrecta o sin respaldo y (b) un criterio que no se cumpla.
Si no encuentras ninguna de las dos cosas, responde exactamente: COMPLETA
Si encuentras alguna, escribe la versión corregida, cambiando solo esos puntos."""


def reflexionar(client, tarea: str, criterios: list[str], max_ciclos: int = 2) -> tuple[str, int]:
    """Genera una respuesta y la revisa como mucho max_ciclos veces. Devuelve (respuesta, ciclos usados)."""
    respuesta = preguntar(client, tarea)
    for ciclo in range(1, max_ciclos + 1):
        revision = preguntar(client, PROMPT_REVISION.format(
            tarea=tarea, criterios="\n".join(f"- {c}" for c in criterios), respuesta=respuesta))
        if revision.strip() == "COMPLETA":
            return respuesta, ciclo
        respuesta = revision
    return respuesta, max_ciclos


if __name__ == "__main__":
    cliente = Anthropic()
    print(preguntar(cliente, "¿Qué falla en este plan: migrar la base de datos el viernes a las 18:00 sin copia previa?", esfuerzo="high"))
    print(autoconsistencia(cliente, "¿Este correo es urgente? 'El servidor de producción no responde desde las 9:00.'", ["urgente", "normal", "ignorar"]))
    print(reflexionar(cliente, "Resume en tres frases qué es MCP.", ["Tres frases exactas", "Menciona host, cliente y servidor"]))
