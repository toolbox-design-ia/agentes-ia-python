# Agente: el tool use de 04_tool_use/one_tool.py dentro de un bucle con tope de pasos.
import os
import anthropic
from dotenv import load_dotenv

load_dotenv()
client = anthropic.Anthropic()
MODEL = os.environ["MODEL"]
MAX_STEPS = 8  # tope de pasos: el agente nunca itera sin fin
ONE_AT_A_TIME = {"type": "auto", "disable_parallel_tool_use": True}  # una herramienta por vuelta
TASK = "Mira la carpeta 05_agent_loop/sample_folder y hazme una lista de lo que tengo que hacer esta semana. Indica de qué archivo sale cada cosa. Responde en texto sencillo, sin negritas."


def list_folder(path):  # herramienta 1: ver qué archivos hay
    if not os.path.isdir(path):
        return "Error: folder not found: " + path
    return "\n".join(os.listdir(path))


def read_file(path):  # herramienta 2: leer un archivo
    if not os.path.isfile(path):
        return "Error: file not found: " + path
    with open(path, encoding="utf-8") as file:
        return file.read()


functions = {"list_folder": list_folder, "read_file": read_file}
tools = [
    {"name": "list_folder", "description": "Lists the files in the folder given in path.",
     "input_schema": {"type": "object", "properties": {"path": {"type": "string"}}, "required": ["path"]}},
    {"name": "read_file", "description": "Reads the text file given in path and returns its content.",
     "input_schema": {"type": "object", "properties": {"path": {"type": "string"}}, "required": ["path"]}},
]

messages = [{"role": "user", "content": TASK}]
print("Task:", TASK)
finished = False
calls = 0   # llamadas al modelo
tokens = 0  # tokens totales (entrada + salida)

for step in range(1, MAX_STEPS + 1):  # el bucle
    response = client.messages.create(model=MODEL, max_tokens=1000, tools=tools, tool_choice=ONE_AT_A_TIME, messages=messages)
    calls = calls + 1
    tokens = tokens + response.usage.input_tokens + response.usage.output_tokens

    if response.stop_reason != "tool_use":  # ya no pide nada: terminó
        print("\nFinal answer:")
        for block in response.content:
            if block.type == "text":
                print(block.text)
        finished = True
        break

    messages.append({"role": "assistant", "content": response.content})
    results = []
    for block in response.content:
        if block.type == "tool_use":
            path = block.input["path"]
            print("Step " + str(step) + ": the model requests " + block.name + "(" + path + ")")
            results.append({"type": "tool_result", "tool_use_id": block.id, "content": functions[block.name](path)})
    messages.append({"role": "user", "content": results})

if not finished:
    print("Stopped: reached the limit of " + str(MAX_STEPS) + " steps.")
print("\nSummary: " + str(calls) + " model calls, " + str(tokens) + " tokens in total.")
