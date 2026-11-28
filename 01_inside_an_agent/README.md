# 01 · Qué hay dentro de un agente: modelo, herramientas y bucle

## Qué hace

Describe las tres piezas de cualquier agente y enseña una sesión real. Esta carpeta no tiene programa propio: el agente que se ve en acción es el de [`05_agent_loop/`](../05_agent_loop/).

## Ejecútalo

Sesión grabada: [`session_example.txt`](session_example.txt). Para generar la tuya, termina [`02_setup/`](../02_setup/) y ejecuta:

```
python 05_agent_loop/agent.py
```

## Qué debes ver

Una línea «Step» por cada vuelta del bucle, la respuesta final y un resumen con las llamadas al modelo y los tokens gastados. El texto exacto varía entre ejecuciones; la forma, no.

## Cómo funciona

Un agente son tres piezas:

1. **Modelo**: decide el siguiente paso a partir de la conversación y de las herramientas disponibles.
2. **Herramientas**: funciones del programa que el modelo puede pedir (leer un archivo, consultar una API). El modelo no ejecuta nada: devuelve la petición y el programa decide si la cumple.
3. **Bucle**: repite «llamar al modelo → ejecutar la herramienta pedida → devolverle el resultado» hasta que el modelo responde sin pedir nada.

```mermaid
flowchart LR
    A[Tarea] --> B[Modelo]
    B -->|pide una herramienta| C[El programa la ejecuta]
    C -->|resultado| B
    B -->|respuesta final| D[Fin]
```

Cada vuelta es una llamada nueva al modelo con todo el historial anterior. Esa es la razón de que un agente cueste más que una sola llamada (ver [`06_agent_vs_workflow/`](../06_agent_vs_workflow/)).

## Límites y errores frecuentes

- Sin tope de pasos, un agente puede iterar sin fin. `agent.py` corta a los 8.
- El modelo solo ve lo que le devuelves: si una herramienta falla en silencio, decide a ciegas.
- Producto y SDK cambian rápido. Lo que caduca vive en este repositorio, no en el libro.
