# 06 · Agente o workflow: cuándo conviene cada uno

## Qué hace

`workflow.py` resuelve la misma tarea que [`agent.py`](../05_agent_loop/agent.py) con pasos fijos en el código: lista la carpeta, lee todos los archivos y hace una sola llamada al modelo. Un **workflow** es un flujo cuyos pasos decide el programador; en un agente los decide el modelo.

## Ejecútalo

Con el entorno activo, desde la carpeta principal: `python 06_agent_vs_workflow/workflow.py` (la redacción de la respuesta varía entre ejecuciones)

## Qué debes ver

```
Paso 1: el código lista 05_agent_loop/sample_folder
Paso 2: el código lee 4 archivos
Paso 3: llamada al modelo

Respuesta final:
Esta es tu lista para esta semana, con el archivo de donde sale cada cosa:

Antes del jueves
- Revisar el contrato (reunion_lunes.txt). Es un acuerdo que te tocaba a ti.

Durante la semana
- Probar la nueva versión de la web y anotar los fallos (reunion_lunes.txt). Es una tarea de todo el equipo.
- Pedir cita en el dentista (tareas.txt).
- Imprimir los billetes del viaje a Sevilla (tareas.txt). Mejor hacerlo antes del sábado.
- Comprar la entrada de la catedral de Sevilla (viaje_sevilla.txt).

Para el viernes
- Pagar el seguro del coche (tareas.txt). Vence ese día.

Para el sábado
- Viaje a Sevilla (viaje_sevilla.txt): tren a las 8:15 desde la estación central, y llevar el DNI. El hotel ya está reservado.

Notas
- Lucía enviará el presupuesto al cliente el miércoles (reunion_lunes.txt). No es tarea tuya, pero conviene tenerlo presente.
- ideas.txt solo tiene ideas sin fecha (aprender a hacer pan, ordenar las fotos del año pasado, probar un curso de fotografía), así que no las he incluido en la lista de esta semana.

Resumen: 1 llamada al modelo, 911 tokens en total.
```

## Comparación

Una ejecución real de cada programa, misma carpeta y misma tarea:

| | `agent.py` | `workflow.py` |
|---|---|---|
| Llamadas al modelo | 6 | 1 |
| Tokens totales | 5966 | 911 |

El agente gasta más porque cada vuelta reenvía el historial; el workflow envía el contenido una sola vez. Si los pasos se conocen de antemano, un workflow es más barato y predecible.

## Cómo funciona

Líneas 12–23: el código lista y lee todos los archivos. Líneas 25–31: una sola llamada con la tarea y los documentos. Líneas 37–38: el resumen, con el formato de `agent.py`.

## Límites y errores frecuentes

- **El workflow falla** si los archivos no caben en una llamada, si no son texto UTF-8 o si solo hacen falta algunos y no se sabe cuáles. **El agente falla** si agota los pasos, si lee de más o de menos, o si necesitas el mismo resultado en cada ejecución.
