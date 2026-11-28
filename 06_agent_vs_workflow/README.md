# 06 · Agente o workflow: cuándo conviene cada uno

## Qué hace

`workflow.py` resuelve la misma tarea que [`agent.py`](../05_agent_loop/agent.py) con pasos fijos en el código: lista la carpeta, lee todos los archivos y hace una sola llamada al modelo. Un **workflow** es un flujo cuyos pasos decide el programador; en un agente los decide el modelo.

## Ejecútalo

Con el entorno activo, desde la raíz del repositorio: `python 06_agent_vs_workflow/workflow.py` (la redacción de la respuesta varía entre ejecuciones)

## Qué debes ver

```
Step 1: the code lists 05_agent_loop/sample_folder
Step 2: the code reads 4 files
Step 3: model call

Final answer:
Esta es tu lista para esta semana, con el archivo de donde sale cada cosa:

Antes del jueves
- Revisar el contrato (reunion_lunes.txt)

Esta semana, sin día fijo
- Probar la nueva versión de la web y anotar los fallos (reunion_lunes.txt)
- Pedir cita en el dentista (tareas.txt)
- Imprimir los billetes del viaje a Sevilla (tareas.txt, y también relacionado con viaje_sevilla.txt)
- Comprar la entrada de la catedral de Sevilla (viaje_sevilla.txt)

Viernes
- Pagar el seguro del coche, que vence ese día (tareas.txt)

Sábado
- Viaje a Sevilla: tren a las 8:15 desde la estación central, y llevar el DNI. El hotel ya está reservado (viaje_sevilla.txt)

Cosas que no son para ti esta semana
- Lucía envía el presupuesto al cliente el miércoles (reunion_lunes.txt). Es tarea suya, pero quizá te interese saberlo.

Sin fecha, por si te sobra tiempo
- Aprender a hacer pan, ordenar las fotos del año pasado y probar un curso de fotografía (ideas.txt). Son ideas sueltas, así que no las he incluido como tareas de la semana.

Un consejo: como el seguro vence el viernes y el viaje es el sábado, conviene imprimir los billetes y comprar la entrada de la catedral a mitad de semana para no dejarlo todo para el final.

Summary: 1 model call, 981 tokens in total.
```

## Comparación

Una ejecución real de cada programa, misma carpeta y misma tarea:

| | `agent.py` | `workflow.py` |
|---|---|---|
| Llamadas al modelo | 6 | 1 |
| Tokens totales | 5908 | 981 |

El agente gasta más porque cada vuelta reenvía el historial; el workflow envía el contenido una sola vez. Si los pasos se conocen de antemano, un workflow es más barato y predecible.

## Cómo funciona

Líneas 12–23: el código lista y lee todos los archivos. Líneas 25–31: una sola llamada con la tarea y los documentos. Líneas 37–38: el resumen, con el formato de `agent.py`.

## Límites y errores frecuentes

- **El workflow falla** si los archivos no caben en una llamada, si no son texto UTF-8 o si solo hacen falta algunos y no se sabe cuáles. **El agente falla** si agota los pasos, si lee de más o de menos, o si necesitas el mismo resultado en cada ejecución.
