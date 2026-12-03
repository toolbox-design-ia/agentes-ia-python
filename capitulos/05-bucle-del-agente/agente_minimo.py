"""Agente mínimo: el ciclo completo sin bibliotecas de agentes (capítulo 5)."""
import json
import os
from pathlib import Path

from anthropic import Anthropic
from dotenv import load_dotenv

load_dotenv()

# Las herramientas solo pueden leer dentro de esta carpeta.
CARPETA_PERMITIDA = Path.cwd().resolve()

TOOLS = [
    {
        "name": "read_file",
        "description": "Lee un archivo de texto de la carpeta de trabajo y devuelve su contenido.",
        "input_schema": {
            "type": "object",
            "properties": {
                "path": {"type": "string", "description": "Ruta relativa del archivo, por ejemplo README.md."}
            },
            "required": ["path"],
        },
    },
    {
        "name": "list_directory",
        "description": "Lista los archivos y carpetas de una ruta dentro de la carpeta de trabajo.",
        "input_schema": {
            "type": "object",
            "properties": {
                "path": {"type": "string", "description": "Ruta relativa de la carpeta. Usa . para la carpeta de trabajo."}
            },
            "required": ["path"],
        },
    },
]


def ruta_segura(path: str) -> Path:
    """Convierte la ruta pedida en absoluta y comprueba que no sale de la carpeta permitida."""
    ruta = (CARPETA_PERMITIDA / path).resolve()
    if not ruta.is_relative_to(CARPETA_PERMITIDA):
        raise PermissionError(f"{path} está fuera de la carpeta de trabajo")
    return ruta


def read_file(path: str) -> str:
    try:
        return ruta_segura(path).read_text(encoding="utf-8")
    except FileNotFoundError:
        return f"[Error] Archivo no encontrado: {path}"
    except Exception as e:
        return f"[Error] {type(e).__name__}: {e}"


def list_directory(path: str) -> str:
    try:
        entradas = sorted(p.name for p in ruta_segura(path).iterdir())
        return "\n".join(entradas) if entradas else "[Carpeta vacía]"
    except FileNotFoundError:
        return f"[Error] Carpeta no encontrada: {path}"
    except Exception as e:
        return f"[Error] {type(e).__name__}: {e}"


TOOL_REGISTRY = {
    "read_file": read_file,
    "list_directory": list_directory,
}

SYSTEM_PROMPT = """Eres un agente que responde preguntas sobre los archivos de una carpeta.
Usa las herramientas solo cuando necesites datos de los archivos.
Responde en cuanto tengas información suficiente.
No inventes resultados de herramientas.
Si una herramienta falla, prueba una alternativa sencilla o explica el fallo."""


def ejecutar_herramienta(nombre: str, argumentos: dict) -> str:
    """Busca la función en el registro y la ejecuta. Siempre devuelve texto."""
    funcion = TOOL_REGISTRY.get(nombre)
    if funcion is None:
        return f"[Error] Herramienta desconocida: {nombre}"
    try:
        return funcion(**argumentos)
    except Exception as e:
        return f"[Error en {nombre}] {type(e).__name__}: {e}"


def run_agent(peticion: str, max_steps: int = 10, client=None) -> str:
    client = client or Anthropic()
    messages = [{"role": "user", "content": peticion}]
    total_entrada = total_salida = 0

    for paso in range(1, max_steps + 1):
        response = client.messages.create(
            model=os.environ["MODEL_STRONG"],
            max_tokens=4096,
            system=SYSTEM_PROMPT,
            tools=TOOLS,
            messages=messages,
        )
        total_entrada += response.usage.input_tokens
        total_salida += response.usage.output_tokens
        print(f"[Paso {paso}] stop_reason={response.stop_reason} "
              f"tokens_entrada={response.usage.input_tokens}")

        if response.stop_reason == "end_turn":
            texto = "".join(b.text for b in response.content if b.type == "text")
            print(f"[Final] tokens de entrada: {total_entrada}, de salida: {total_salida}")
            return texto

        if response.stop_reason != "tool_use":
            # max_tokens, refusal u otro motivo: se para de forma controlada.
            return f"[Parada] El modelo se detuvo con stop_reason={response.stop_reason}"

        messages.append({"role": "assistant", "content": response.content})
        resultados = []
        for block in response.content:
            if block.type != "tool_use":
                continue
            print(f"[Acción] {block.name}({json.dumps(block.input, ensure_ascii=False)})")
            observacion = ejecutar_herramienta(block.name, block.input)
            print(f"[Observación] {observacion[:120]}")
            resultados.append({
                "type": "tool_result",
                "tool_use_id": block.id,
                "content": observacion,
            })
        messages.append({"role": "user", "content": resultados})

    return f"[Límite] El agente alcanzó {max_steps} pasos sin terminar la tarea."


if __name__ == "__main__":
    print(run_agent("¿Qué archivos hay en esta carpeta y de qué trata README.md?"))
