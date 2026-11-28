# Provoca dos errores típicos de la API y muestra cómo leerlos.
import os
import anthropic
from dotenv import load_dotenv

load_dotenv()
messages = [{"role": "user", "content": "Hola"}]


def try_call(title, client, model):
    print("--- " + title)
    try:
        client.messages.create(model=model, max_tokens=20, messages=messages)
        print("No error.")
    except anthropic.APIStatusError as error:
        print("status_code:", error.status_code)
        print("Message:", error.message)
    print()


# Error 1: clave inválida
try_call("Error 1: invalid API key", anthropic.Anthropic(api_key="invalid-key"), os.environ["MODEL"])

# Error 2: modelo inexistente
try_call("Error 2: unknown model", anthropic.Anthropic(), "unknown-model")

print("401: credentials · 404: not found · 429: rate limit · 5xx: server error")
