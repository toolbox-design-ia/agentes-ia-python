# 07 · Déjalo trabajar solo: el bucle

## Qué hace

Un agente completo. Es `one_tool.py` con dos herramientas y un **bucle** (repetir pasos hasta acabar), la **pieza 3**. Le das una tarea, mira la carpeta `sample_folder/`, lee los archivos que necesita y te responde.

## Ejecútalo

Con el entorno activado, desde la carpeta principal: `python 07_agent_loop/agent.py`

## Qué debes ver

```
Tarea: Mira la carpeta 07_agent_loop/sample_folder y hazme una lista de lo que tengo que hacer esta semana. Indica de qué archivo sale cada cosa. Responde en texto sencillo, sin negritas.
Paso 1: el modelo pide list_folder(07_agent_loop/sample_folder)
Paso 2: el modelo pide read_file(07_agent_loop/sample_folder/reunion_lunes.txt)
Paso 3: el modelo pide read_file(07_agent_loop/sample_folder/tareas.txt)
Paso 4: el modelo pide read_file(07_agent_loop/sample_folder/ideas.txt)
Paso 5: el modelo pide read_file(07_agent_loop/sample_folder/viaje_sevilla.txt)

Respuesta final:
Esta es tu lista para esta semana, con el archivo de donde sale cada cosa.

Con fecha:
- Revisar el contrato antes del jueves (reunion_lunes.txt)
- Pagar el seguro del coche, que vence el viernes (tareas.txt)
- Viaje a Sevilla el sábado, con el tren a las 8:15 desde la estación central (viaje_sevilla.txt)

Sin fecha concreta:
- Probar la nueva versión de la web y anotar los fallos (reunion_lunes.txt)
- Imprimir los billetes del viaje a Sevilla (tareas.txt). Deberías hacerlo antes del sábado.
- Comprar la entrada de la catedral de Sevilla (viaje_sevilla.txt). También conviene hacerlo antes del sábado.
- Llevar el DNI al viaje (viaje_sevilla.txt)
- Pedir cita en el dentista (tareas.txt)

Lucía envía el presupuesto al cliente el miércoles (reunion_lunes.txt). Es tarea suya, no tuya. Solo tenlo presente por si depende de ti.

El archivo ideas.txt tiene ideas sin fecha, como aprender a hacer pan, ordenar las fotos del año pasado y probar un curso de fotografía. No las he incluido porque no son tareas de esta semana.
```

Los pasos pueden variar: el agente decide solo qué archivos lee y en qué orden.

## Cómo funciona

- Líneas 9–11: `MAX_STEPS` es el **tope de pasos**; `ONE_AT_A_TIME` hace que el modelo pida las herramientas de una en una; `TASK` es la tarea, cámbiala por la tuya.
- Líneas 14–47: las dos herramientas y su descripción. Si algo no existe, devuelven un texto de error en vez de romperse.
- Línea 53: el **bucle**. Cada vuelta es una llamada al modelo.
- Líneas 56–62: si ya no pide herramientas, imprimes su respuesta y terminas.
- Líneas 64–71: si las pide, las ejecutas, avisas por pantalla y le devuelves los resultados.
- Líneas 73–74: si se agotan los pasos, avisa y se detiene.

El agente solo lee: no puede escribir ni borrar. Prueba con una carpeta tuya.

## Si falla

1. **«Error: no existe la carpeta…»**: no estás en la carpeta principal.
2. **«Me detuve: llegué al tope de 8 pasos»**: la tarea necesitaba más vueltas. Sube `MAX_STEPS` o simplifica la tarea.
3. **`KeyError: 'MODEL'`** o **401**: mira los errores de `04_first_conversation/`.
