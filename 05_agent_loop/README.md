# 05 · El bucle del agente en 70 líneas de Python

## Qué hace

`agent.py` es `one_tool.py` con dos herramientas (`list_folder`, `read_file`) dentro de un bucle. Recibe una tarea sobre `sample_folder/`, decide qué archivos leer y responde. Imprime una línea «Paso» por vuelta y, al final, las llamadas y los tokens totales.

## Ejecútalo

Con el entorno activo, desde la carpeta principal: `python 05_agent_loop/agent.py`

## Qué debes ver

Pasos y redacción varían entre ejecuciones:

```
Tarea: Mira la carpeta 05_agent_loop/sample_folder y hazme una lista de lo que tengo que hacer esta semana. Indica de qué archivo sale cada cosa. Responde en texto sencillo, sin negritas.
Paso 1: el modelo pide list_folder(05_agent_loop/sample_folder)
Paso 2: el modelo pide read_file(05_agent_loop/sample_folder/reunion_lunes.txt)
Paso 3: el modelo pide read_file(05_agent_loop/sample_folder/tareas.txt)
Paso 4: el modelo pide read_file(05_agent_loop/sample_folder/ideas.txt)
Paso 5: el modelo pide read_file(05_agent_loop/sample_folder/viaje_sevilla.txt)

Respuesta final:
Esta es tu lista para esta semana:

Con fecha concreta:
- Revisar el contrato antes del jueves (reunion_lunes.txt).
- Pagar el seguro del coche, que vence el viernes (tareas.txt).
- Viaje a Sevilla el sábado: tren a las 8:15 desde la estación central y llevar el DNI (viaje_sevilla.txt).

Sin día fijo, pero antes del viaje:
- Probar la nueva versión de la web y anotar los fallos (reunion_lunes.txt).
- Imprimir los billetes del viaje a Sevilla (tareas.txt).
- Comprar la entrada de la catedral de Sevilla (viaje_sevilla.txt).
- Pedir cita en el dentista (tareas.txt).

Cosas de otras personas:
- Lucía envía el presupuesto al cliente el miércoles (reunion_lunes.txt). No es tuyo, pero conviene tenerlo presente.

El archivo ideas.txt (aprender a hacer pan, ordenar las fotos, probar un curso de fotografía) no tiene fecha. Lo he dejado fuera porque no parece cosa de esta semana.

Resumen: 6 llamadas al modelo, 5966 tokens en total.
```

## Cómo funciona

- Líneas 9–11: `MAX_STEPS` (tope de pasos), `ONE_AT_A_TIME` (una herramienta por vuelta) y `TASK`.
- Líneas 14–24: las herramientas; ante una ruta inexistente devuelven un texto de error en vez de lanzar una excepción.
- Líneas 27–33: tabla de funciones y definiciones de herramientas.
- Líneas 41–44: el bucle; cada vuelta es una llamada y suma sus tokens.
- Líneas 46–52: si el modelo no pide herramientas, imprime la respuesta y sale.
- Líneas 54–61: si las pide, las ejecuta, imprime el «Paso» y devuelve los resultados.
- Líneas 63–65: aviso si se agotan los pasos, y resumen.

## Límites y errores frecuentes

- «Me detuve: llegué al tope de 8 pasos»: la tarea necesita más vueltas. Sube `MAX_STEPS` o acota la tarea.
- Cada vuelta reenvía el historial completo: el coste crece más rápido que el número de pasos.
- Las herramientas solo leen. Ninguna escribe ni borra.
- `Error: no existe la carpeta…`: ejecuta desde la carpeta principal.
