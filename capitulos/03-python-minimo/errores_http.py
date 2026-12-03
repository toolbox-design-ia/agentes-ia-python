import os
import requests
from dotenv import load_dotenv

load_dotenv()

url = "https://api.anthropic.com/v1/messages"
headers = {
    "x-api-key": os.environ["ANTHROPIC_API_KEY"],
    "anthropic-version": "2023-06-01",
    "content-type": "application/json",
}
payload = {
    "model": os.environ["MODEL_FAST"],
    "max_tokens": 256,
    "messages": [{"role": "user", "content": "¿Qué es un agente de IA?"}],
}

try:
    response = requests.post(url, headers=headers, json=payload, timeout=30)
    response.raise_for_status()
    datos = response.json()
except requests.exceptions.Timeout:
    print("El servidor tardó demasiado. Vuelve a intentarlo.")
except requests.exceptions.HTTPError:
    print(f"Error {response.status_code}: {response.text}")
except requests.exceptions.ConnectionError:
    print("No se pudo conectar. Revisa la conexión y la dirección.")
else:
    print(datos["content"][0]["text"])
