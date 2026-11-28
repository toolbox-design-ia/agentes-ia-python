# Una herramienta, una sola vuelta: el modelo pide leer un archivo y tu código lo hace.
import os
import anthropic
from dotenv import load_dotenv

load_dotenv()
client = anthropic.Anthropic()
MODEL = os.environ["MODEL"]


def read_file(path):  # la herramienta: tu código, no el modelo, lee el archivo
    with open(path, encoding="utf-8") as file:
        return file.read()


tools = [{
    "name": "read_file",
    "description": "Lee un archivo de texto y devuelve su contenido.",
    "input_schema": {
        "type": "object",
        "properties": {"path": {"type": "string", "description": "Ruta del archivo"}},
        "required": ["path"],
    },
}]

messages = [{"role": "user", "content": "Lee 06_first_tool/notes.txt y dime qué tengo que hacer el sábado. Responde en texto sencillo, sin negritas."}]
response = client.messages.create(model=MODEL, max_tokens=500, tools=tools, messages=messages)

if response.stop_reason == "tool_use":  # el modelo pide usar una herramienta
    messages.append({"role": "assistant", "content": response.content})
    results = []
    for block in response.content:
        if block.type == "tool_use":
            print("El modelo pide leer:", block.input["path"])
            results.append({"type": "tool_result", "tool_use_id": block.id, "content": read_file(block.input["path"])})
    messages.append({"role": "user", "content": results})
    response = client.messages.create(model=MODEL, max_tokens=500, tools=tools, messages=messages)

for block in response.content:
    if block.type == "text":
        print("Respuesta final:", block.text)
