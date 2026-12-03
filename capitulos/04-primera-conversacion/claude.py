import os
from anthropic import Anthropic
from dotenv import load_dotenv

load_dotenv()
cliente = Anthropic()  # lee ANTHROPIC_API_KEY

respuesta = cliente.messages.create(
    model=os.environ["MODEL_FAST"],
    max_tokens=256,
    messages=[{
        "role": "user",
        "content": "Explica en tres frases qué hace un agente de IA cuando usa una herramienta.",
    }],
)

print(respuesta.content[0].text)
print("Motivo de parada:", respuesta.stop_reason)
print("Tokens de entrada:", respuesta.usage.input_tokens)
print("Tokens de salida:", respuesta.usage.output_tokens)
