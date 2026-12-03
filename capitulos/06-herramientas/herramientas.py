"""Herramientas con contrato, validación y resultados útiles (capítulo 6).

Se ejecuta sin clave de API: el bloque final simula peticiones del modelo,
válidas e inválidas, y muestra lo que recibiría el modelo en cada caso.
"""
import json
from pathlib import Path

from jsonschema import Draft202012Validator

CARPETA_BASE = Path.cwd().resolve()
MAX_CARACTERES = 2000
TAREAS: list[dict] = []  # almacén de ejemplo en memoria

HERRAMIENTAS = [
    {
        "name": "leer_archivo",
        "description": (
            "Lee un archivo de texto de la carpeta del proyecto. "
            "Úsala cuando el usuario pida ver o revisar un documento concreto. "
            "No sirve para archivos binarios ni fuera de la carpeta del proyecto. "
            f"Devuelve como mucho {MAX_CARACTERES} caracteres a partir de 'desde'; "
            "si el archivo es más largo, indica cómo pedir el resto."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "ruta": {"type": "string", "description": "Ruta relativa desde la carpeta del proyecto, por ejemplo notas/acta.md."},
                "desde": {"type": "integer", "minimum": 0, "description": "Carácter desde el que empezar. Omitir para leer desde el principio."},
            },
            "required": ["ruta"],
            "additionalProperties": False,
        },
    },
    {
        "name": "crear_tarea",
        "description": (
            "Crea una tarea en la lista del proyecto. "
            "Úsala solo cuando el usuario pida expresamente registrar una tarea. "
            "Devuelve el identificador de la tarea creada."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "titulo": {"type": "string", "maxLength": 80, "description": "Título breve, como mucho 80 caracteres."},
                "prioridad": {"type": "string", "enum": ["alta", "media", "baja"], "description": "Prioridad inicial."},
                "etiquetas": {"type": "array", "items": {"type": "string"}, "description": "Etiquetas para clasificar la tarea. Puede estar vacía."},
            },
            "required": ["titulo", "prioridad"],
            "additionalProperties": False,
        },
    },
]


def validar(argumentos: dict, esquema: dict) -> list[str]:
    """Devuelve la lista de errores de validación (vacía si los argumentos son correctos)."""
    validador = Draft202012Validator(esquema)
    errores = sorted(validador.iter_errors(argumentos), key=lambda e: list(e.path))
    return [f"{'/'.join(map(str, e.path)) or 'argumentos'}: {e.message}" for e in errores]


def leer_archivo(ruta: str, desde: int = 0) -> dict:
    destino = (CARPETA_BASE / ruta).resolve()
    if not destino.is_relative_to(CARPETA_BASE):
        return {"exito": False, "contenido": "Ruta no permitida: está fuera de la carpeta del proyecto."}
    if not destino.is_file():
        existentes = ", ".join(sorted(p.name for p in destino.parent.glob("*"))[:10]) if destino.parent.is_dir() else "ninguno"
        return {"exito": False, "contenido": f"No existe el archivo '{ruta}'. Archivos en esa carpeta: {existentes}."}
    try:
        texto = destino.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        return {"exito": False, "contenido": f"'{ruta}' no es un archivo de texto UTF-8."}
    fragmento = texto[desde:desde + MAX_CARACTERES]
    resto = len(texto) - (desde + len(fragmento))
    aviso = f"\n[Quedan {resto} caracteres. Pide desde={desde + len(fragmento)} para continuar.]" if resto > 0 else ""
    return {"exito": True, "contenido": fragmento + aviso}


def crear_tarea(titulo: str, prioridad: str, etiquetas: list[str] | None = None) -> dict:
    tarea = {"id": f"TK-{len(TAREAS) + 1:04d}", "titulo": titulo, "prioridad": prioridad, "etiquetas": etiquetas or []}
    TAREAS.append(tarea)
    return {"exito": True, "id_tarea": tarea["id"], "contenido": f"Tarea {tarea['id']} creada con prioridad {prioridad}."}


FUNCIONES = {"leer_archivo": leer_archivo, "crear_tarea": crear_tarea}
ESQUEMAS = {h["name"]: h["input_schema"] for h in HERRAMIENTAS}


def ejecutar_herramienta(nombre: str, argumentos: dict) -> str:
    """Valida, ejecuta y devuelve siempre un texto JSON con 'exito' y 'contenido'."""
    if nombre not in FUNCIONES:
        resultado = {"exito": False, "contenido": f"Herramienta desconocida: {nombre}. Disponibles: {', '.join(FUNCIONES)}."}
    elif errores := validar(argumentos, ESQUEMAS[nombre]):
        resultado = {"exito": False, "contenido": "Argumentos no válidos: " + "; ".join(errores)}
    else:
        try:
            resultado = FUNCIONES[nombre](**argumentos)
        except Exception as e:
            resultado = {"exito": False, "contenido": f"Error al ejecutar {nombre}: {type(e).__name__}: {e}"}
    return json.dumps(resultado, ensure_ascii=False)


if __name__ == "__main__":
    pruebas = [
        ("crear_tarea", {"titulo": "Revisar presupuesto", "prioridad": "alta"}),
        ("crear_tarea", {"titulo": "Sin prioridad"}),
        ("crear_tarea", {"titulo": "X", "prioridad": "urgente", "color": "rojo"}),
        ("leer_archivo", {"ruta": "../../etc/passwd"}),
        ("leer_archivo", {"ruta": "no_existe.md"}),
        ("leer_archivo", {"ruta": Path(__file__).name, "desde": 0}),
        ("borrar_todo", {}),
    ]
    for nombre, argumentos in pruebas:
        print(f"{nombre}({argumentos})\n  -> {ejecutar_herramienta(nombre, argumentos)[:200]}\n")
