# Muestra la respuesta completa del modelo y señala sus partes.
import os
import anthropic
from dotenv import load_dotenv

load_dotenv()
client = anthropic.Anthropic()

response = client.messages.create(
    model=os.environ["MODEL"],
    max_tokens=300,
    messages=[{"role": "user", "content": "Dime un color y por qué, en una frase."}],
)

print("=== La respuesta completa (JSON) ===")
print(response.model_dump_json(indent=2))

print()
print("=== Las partes que importan ===")
print("Texto de la respuesta (content):", response.content[0].text)
print("Por qué se detuvo (stop_reason):", response.stop_reason)
print("Tokens que enviaste (usage.input_tokens):", response.usage.input_tokens)
print("Tokens que recibiste (usage.output_tokens):", response.usage.output_tokens)
