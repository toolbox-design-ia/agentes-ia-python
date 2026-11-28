# Tool use: el modelo pide ejecutar una función y el programa la ejecuta. Una sola vuelta.
import os
import anthropic
from dotenv import load_dotenv

load_dotenv()
client = anthropic.Anthropic()
MODEL = os.environ["MODEL"]


def read_file(path):  # la herramienta es una función del programa: el modelo no lee nada
    with open(path, encoding="utf-8") as file:
        return file.read()


tools = [{
    "name": "read_file",
    "description": "Reads a text file and returns its content.",
    "input_schema": {
        "type": "object",
        "properties": {"path": {"type": "string", "description": "File path"}},
        "required": ["path"],
    },
}]

messages = [{"role": "user", "content": "Lee 04_tool_use/notes.txt y dime qué tengo que hacer el sábado. Responde en texto sencillo, sin negritas."}]
response = client.messages.create(model=MODEL, max_tokens=500, tools=tools, messages=messages)

if response.stop_reason == "tool_use":  # el modelo pide ejecutar una herramienta
    messages.append({"role": "assistant", "content": response.content})
    results = []
    for block in response.content:
        if block.type == "tool_use":
            print("The model requests read_file:", block.input["path"])
            results.append({"type": "tool_result", "tool_use_id": block.id, "content": read_file(block.input["path"])})
    messages.append({"role": "user", "content": results})
    response = client.messages.create(model=MODEL, max_tokens=500, tools=tools, messages=messages)

for block in response.content:
    if block.type == "text":
        print("Final answer:", block.text)
