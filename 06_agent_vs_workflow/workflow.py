# Workflow: la misma tarea que 05_agent_loop/agent.py, con los pasos fijos en el código.
import os
import anthropic
from dotenv import load_dotenv

load_dotenv()
client = anthropic.Anthropic()
MODEL = os.environ["MODEL"]
FOLDER = "05_agent_loop/sample_folder"  # la misma carpeta que usa agent.py
TASK = "Estos son los archivos de la carpeta " + FOLDER + ". Hazme una lista de lo que tengo que hacer esta semana. Indica de qué archivo sale cada cosa. Responde en texto sencillo, sin negritas."

# Paso 1 (código): listar la carpeta
names = sorted(os.listdir(FOLDER))
print("Paso 1: el código lista " + FOLDER)

# Paso 2 (código): leer todos los archivos, sin que el modelo decida cuáles
documents = ""
for name in names:
    path = os.path.join(FOLDER, name)
    if os.path.isfile(path):
        with open(path, encoding="utf-8") as file:
            documents = documents + "--- " + name + " ---\n" + file.read() + "\n"
print("Paso 2: el código lee " + str(len(names)) + " archivos")

# Paso 3 (modelo): una sola llamada con todo el contenido
print("Paso 3: llamada al modelo")
response = client.messages.create(
    model=MODEL,
    max_tokens=1000,
    messages=[{"role": "user", "content": TASK + "\n\n" + documents}],
)
print("\nRespuesta final:")
for block in response.content:
    if block.type == "text":
        print(block.text)

tokens = response.usage.input_tokens + response.usage.output_tokens
print("\nResumen: 1 llamada al modelo, " + str(tokens) + " tokens en total.")
