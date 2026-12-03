"""Agente con el OpenAI Agents SDK: herramienta propia, sesión y validación de entrada (capítulo 10).

Uso: python openai_agents_demo.py
Necesita OPENAI_API_KEY y OPENAI_MODEL en .env.
"""
import os

from agents import (Agent, GuardrailFunctionOutput, Runner, SQLiteSession,
                    function_tool, input_guardrail)
from dotenv import load_dotenv

load_dotenv()


@function_tool
def contar_palabras(texto: str) -> int:
    """Cuenta las palabras de un texto."""
    return len(texto.split())


@input_guardrail
async def sin_datos_personales(ctx, agente, entrada) -> GuardrailFunctionOutput:
    """Detiene la ejecución si la petición incluye algo que parece un número de tarjeta."""
    texto = entrada if isinstance(entrada, str) else str(entrada)
    digitos = sum(c.isdigit() for c in texto)
    return GuardrailFunctionOutput(output_info={"digitos": digitos}, tripwire_triggered=digitos >= 13)


asistente = Agent(
    name="Asistente editorial",
    instructions="Ayudas a revisar textos. Usa contar_palabras cuando te pidan una longitud.",
    model=os.environ["OPENAI_MODEL"],
    tools=[contar_palabras],
    input_guardrails=[sin_datos_personales],
)

if __name__ == "__main__":
    sesion = SQLiteSession("revision-001", "sesiones.db")
    resultado = Runner.run_sync(asistente, "¿Cuántas palabras tiene 'El agente lee y responde'?", session=sesion)
    print(resultado.final_output)
    resultado = Runner.run_sync(asistente, "¿Y si le añado tres palabras más?", session=sesion)
    print(resultado.final_output)
