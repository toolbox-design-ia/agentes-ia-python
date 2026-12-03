"""Dos agentes con contextos separados: un investigador y un revisor (capítulo 15).

El investigador extrae afirmaciones de unos documentos, citando el fragmento literal.
El revisor comprueba cada afirmación por separado y en paralelo, viendo solo la
afirmación y el documento citado, nunca el razonamiento del investigador.
Uso: python investigador_revisor.py carpeta_con_txt "pregunta"
"""
import json
import os
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from anthropic import Anthropic
from dotenv import load_dotenv

load_dotenv()

ESQUEMA_AFIRMACIONES = {
    "type": "object",
    "properties": {"afirmaciones": {"type": "array", "items": {
        "type": "object",
        "properties": {"texto": {"type": "string"}, "archivo": {"type": "string"}, "cita": {"type": "string"}},
        "required": ["texto", "archivo", "cita"], "additionalProperties": False}}},
    "required": ["afirmaciones"], "additionalProperties": False,
}
ESQUEMA_VEREDICTO = {
    "type": "object",
    "properties": {"veredicto": {"type": "string", "enum": ["respaldada", "parcial", "no_respaldada"]},
                   "motivo": {"type": "string"}},
    "required": ["veredicto", "motivo"], "additionalProperties": False,
}

SISTEMA_INVESTIGADOR = """Respondes preguntas a partir de los documentos que recibes.
Devuelve afirmaciones breves. Cada una indica el archivo y copia literalmente
el fragmento que la sostiene. No afirmes nada que no esté en los documentos."""

SISTEMA_REVISOR = """Compruebas si una afirmación está respaldada por un documento.
Parte de que la afirmación puede ser incorrecta. Es 'respaldada' solo si el documento
dice lo mismo; 'parcial' si dice algo parecido pero más limitado; 'no_respaldada' si no lo dice
o dice otra cosa. Explica el motivo en una frase."""


def llamar(client, sistema, contenido, esquema, modelo):
    respuesta = client.messages.create(
        model=os.environ[modelo], max_tokens=2048, system=sistema,
        messages=[{"role": "user", "content": contenido}],
        output_config={"format": {"type": "json_schema", "schema": esquema}},
    )
    return json.loads(next(b.text for b in respuesta.content if b.type == "text"))


def investigar(client, pregunta: str, documentos: dict[str, str]) -> list[dict]:
    corpus = "\n\n".join(f"<documento archivo='{n}'>\n{t}\n</documento>" for n, t in documentos.items())
    datos = llamar(client, SISTEMA_INVESTIGADOR, f"{corpus}\n\nPregunta: {pregunta}",
                   ESQUEMA_AFIRMACIONES, "MODEL_STRONG")
    return datos["afirmaciones"]


def revisar(client, afirmacion: dict, documentos: dict[str, str]) -> dict:
    # Contexto mínimo: la afirmación y el documento que cita. Nada más.
    documento = documentos.get(afirmacion["archivo"])
    if documento is None:
        return {**afirmacion, "veredicto": "no_respaldada", "motivo": "cita un archivo que no existe"}
    if afirmacion["cita"] not in documento:  # comprobación barata, sin modelo
        return {**afirmacion, "veredicto": "no_respaldada", "motivo": "la cita no aparece literalmente en el documento"}
    contenido = f"Afirmación: {afirmacion['texto']}\n\nDocumento {afirmacion['archivo']}:\n{documento}"
    return {**afirmacion, **llamar(client, SISTEMA_REVISOR, contenido, ESQUEMA_VEREDICTO, "MODEL_FAST")}


def en_paralelo(funcion, elementos, max_hilos: int = 5) -> list:
    """Ejecuta funcion(elemento) a la vez para elementos independientes y conserva el orden."""
    with ThreadPoolExecutor(max_workers=max_hilos) as pool:
        return list(pool.map(funcion, elementos))


def investigar_y_revisar(client, pregunta: str, documentos: dict[str, str]) -> list[dict]:
    afirmaciones = investigar(client, pregunta, documentos)
    return en_paralelo(lambda a: revisar(client, a, documentos), afirmaciones)


if __name__ == "__main__":
    carpeta, pregunta = Path(sys.argv[1]), " ".join(sys.argv[2:])
    docs = {p.name: p.read_text(encoding="utf-8") for p in sorted(carpeta.glob("*.txt"))}
    for r in investigar_y_revisar(Anthropic(), pregunta, docs):
        print(f"[{r['veredicto']}] {r['texto']} ({r['archivo']}) - {r['motivo']}")
