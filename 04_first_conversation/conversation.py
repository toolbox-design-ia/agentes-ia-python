# Primera conversación: un mensaje, una respuesta.
import os
import anthropic
from dotenv import load_dotenv

load_dotenv()  # lee la clave y el modelo del archivo .env
client = anthropic.Anthropic()  # el cliente que habla con Anthropic

response = client.messages.create(
    model=os.environ["MODEL"],
    max_tokens=300,  # límite de longitud de la respuesta
    messages=[{"role": "user", "content": "Explícame en dos frases qué es un agente de IA."}],
)
print(response.content[0].text)
