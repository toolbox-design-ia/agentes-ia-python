# Provoca dos errores típicos de la API para que sepas leerlos.
import os
import anthropic
from dotenv import load_dotenv

load_dotenv()
messages = [{"role": "user", "content": "Hola"}]


def try_call(title, client, model):
    print("--- " + title)
    try:
        client.messages.create(model=model, max_tokens=20, messages=messages)
        print("No hubo error.")
    except anthropic.APIStatusError as error:
        print("status_code:", error.status_code)
        print("Mensaje:", error.message)
    print()


# Error 1: clave inválida
try_call("Error 1: clave inválida", anthropic.Anthropic(api_key="clave-falsa"), os.environ["MODEL"])

# Error 2: modelo inexistente
try_call("Error 2: modelo inexistente", anthropic.Anthropic(), "modelo-que-no-existe")

print("401: credenciales · 404: recurso inexistente · 429: límite de peticiones · 5xx: fallo del servidor")
