# Un agente: la herramienta de one_tool.py (ahora son dos) dentro de un bucle.
import os
import anthropic
from dotenv import load_dotenv

load_dotenv()
client = anthropic.Anthropic()
MODEL = os.environ["MODEL"]
MAX_STEPS = 8  # tope de pasos: así el agente nunca da vueltas sin fin
ONE_AT_A_TIME = {"type": "auto", "disable_parallel_tool_use": True}  # que pida las herramientas de una en una
TASK = "Mira la carpeta 07_agent_loop/sample_folder y hazme una lista de lo que tengo que hacer esta semana. Indica de qué archivo sale cada cosa. Responde en texto sencillo, sin negritas."


def list_folder(path):  # herramienta 1: ver qué archivos hay
    if not os.path.isdir(path):
        return "Error: no existe la carpeta " + path
    return "\n".join(os.listdir(path))


def read_file(path):  # herramienta 2: leer un archivo
    if not os.path.isfile(path):
        return "Error: no existe el archivo " + path
    with open(path, encoding="utf-8") as file:
        return file.read()


functions = {"list_folder": list_folder, "read_file": read_file}
tools = [
    {
        "name": "list_folder",
        "description": "Lista los archivos de una carpeta.",
        "input_schema": {
            "type": "object",
            "properties": {"path": {"type": "string", "description": "Ruta de la carpeta"}},
            "required": ["path"],
        },
    },
    {
        "name": "read_file",
        "description": "Lee un archivo de texto y devuelve su contenido.",
        "input_schema": {
            "type": "object",
            "properties": {"path": {"type": "string", "description": "Ruta del archivo"}},
            "required": ["path"],
        },
    },
]

messages = [{"role": "user", "content": TASK}]
print("Tarea:", TASK)
finished = False

for step in range(1, MAX_STEPS + 1):  # el bucle
    response = client.messages.create(model=MODEL, max_tokens=1000, tools=tools, tool_choice=ONE_AT_A_TIME, messages=messages)

    if response.stop_reason != "tool_use":  # ya no pide nada: terminó
        print("\nRespuesta final:")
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
            print("Paso " + str(step) + ": el modelo pide " + block.name + "(" + path + ")")
            results.append({"type": "tool_result", "tool_use_id": block.id, "content": functions[block.name](path)})
    messages.append({"role": "user", "content": results})

if not finished:
    print("Me detuve: llegué al tope de " + str(MAX_STEPS) + " pasos.")
