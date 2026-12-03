import os
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()
cliente = OpenAI()  # lee OPENAI_API_KEY

respuesta = cliente.responses.create(
    model=os.environ["OPENAI_MODEL"],
    input="Explica en tres frases qué hace un agente de IA cuando usa una herramienta.",
    max_output_tokens=500,
)

print(respuesta.output_text)
print("Estado:", respuesta.status)
print("Tokens de entrada:", respuesta.usage.input_tokens)
print("Tokens de salida:", respuesta.usage.output_tokens)
