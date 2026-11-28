# Una llamada al modelo y las partes de su respuesta.
import os
import anthropic
from dotenv import load_dotenv

load_dotenv()  # lee ANTHROPIC_API_KEY y MODEL del archivo .env
client = anthropic.Anthropic()

response = client.messages.create(
    model=os.environ["MODEL"],
    max_tokens=300,  # tope de tokens de la respuesta
    messages=[{"role": "user", "content": "Explica en dos frases qué es un agente de IA."}],
)

print("Texto:", response.content[0].text)
print("stop_reason:", response.stop_reason)
print("Tokens de entrada:", response.usage.input_tokens)
print("Tokens de salida:", response.usage.output_tokens)
