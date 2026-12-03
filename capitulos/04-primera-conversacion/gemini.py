import os
from google import genai
from dotenv import load_dotenv

load_dotenv()
cliente = genai.Client()  # lee GEMINI_API_KEY

respuesta = cliente.interactions.create(
    model=os.environ["GEMINI_MODEL"],
    input="Explica en tres frases qué hace un agente de IA cuando usa una herramienta.",
    generation_config={"max_output_tokens": 500},
)

print(respuesta.output_text)
print("Estado:", respuesta.status)
print("Tokens de entrada:", respuesta.usage.total_input_tokens)
print("Tokens de salida:", respuesta.usage.total_output_tokens)
