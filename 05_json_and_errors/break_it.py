# Provoca dos errores típicos a propósito, para que aprendas a leerlos.
import os
import anthropic
from dotenv import load_dotenv

load_dotenv()
messages = [{"role": "user", "content": "Hola"}]


def try_call(title, client, model):
    print("--- " + title)
    try:
        client.messages.create(model=model, max_tokens=20, messages=messages)
        print("No hubo error (¿seguro que lo rompiste?)")
    except anthropic.APIStatusError as error:
        print("Código del error (status_code):", error.status_code)
        print("Mensaje de Anthropic:", error.message)
    print()


# Error 1: una clave falsa
try_call("Error 1: clave falsa", anthropic.Anthropic(api_key="clave-falsa"), os.environ["MODEL"])

# Error 2: un modelo que no existe
try_call("Error 2: modelo inventado", anthropic.Anthropic(), "modelo-que-no-existe")

print("Regla rápida: 401 = tu clave no vale · 404 = no existe lo que pides")
print("429 = vas demasiado rápido · 500 o más = el fallo es de Anthropic")
