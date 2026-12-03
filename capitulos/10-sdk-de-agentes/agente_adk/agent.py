"""Agente con el Agent Development Kit (ADK) de Google (capítulo 10).

Desde la carpeta capitulos/10-sdk-de-agentes:  adk run agente_adk   o   adk web
Necesita GEMINI_API_KEY y GEMINI_MODEL en .env.
"""
import os

from dotenv import load_dotenv
from google.adk import Agent

load_dotenv()


def contar_palabras(texto: str) -> dict:
    """Cuenta las palabras de un texto.

    Args:
        texto: El texto que hay que medir.

    Returns:
        Un diccionario con el número de palabras.
    """
    return {"palabras": len(texto.split())}


root_agent = Agent(
    name="asistente_editorial",
    model=os.environ.get("GEMINI_MODEL", "gemini-3.8-flash"),
    instruction="Ayudas a revisar textos. Usa contar_palabras cuando te pidan una longitud. Responde en español.",
    tools=[contar_palabras],
)
