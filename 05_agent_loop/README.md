# 05 · El bucle del agente en 70 líneas de Python

## Qué hace

`agent.py` es `one_tool.py` con dos herramientas (`list_folder`, `read_file`) dentro de un bucle. Recibe una tarea sobre `sample_folder/`, decide qué archivos leer y responde. Imprime una línea «Step» por vuelta y, al final, las llamadas y los tokens totales.

## Ejecútalo

Con el entorno activo, desde la raíz del repositorio: `python 05_agent_loop/agent.py`

## Qué debes ver

Pasos y redacción varían entre ejecuciones:

```
Task: Mira la carpeta 05_agent_loop/sample_folder y hazme una lista de lo que tengo que hacer esta semana. Indica de qué archivo sale cada cosa. Responde en texto sencillo, sin negritas.
Step 1: the model requests list_folder(05_agent_loop/sample_folder)
Step 2: the model requests read_file(05_agent_loop/sample_folder/reunion_lunes.txt)
Step 3: the model requests read_file(05_agent_loop/sample_folder/tareas.txt)
Step 4: the model requests read_file(05_agent_loop/sample_folder/ideas.txt)
Step 5: the model requests read_file(05_agent_loop/sample_folder/viaje_sevilla.txt)

Final answer:
Esta es tu lista para esta semana, con el archivo de donde sale cada cosa.

Con fecha:
- Revisar el contrato antes del jueves (reunion_lunes.txt).
- Pagar el seguro del coche, que vence el viernes (tareas.txt).
- Viaje a Sevilla el sábado, con tren a las 8:15 desde la estación central (viaje_sevilla.txt).

Sin fecha concreta:
- Probar la nueva versión de la web y anotar los fallos (reunion_lunes.txt).
- Imprimir los billetes del viaje a Sevilla (tareas.txt). Mejor hacerlo antes del sábado.
- Comprar la entrada de la catedral de Sevilla (viaje_sevilla.txt). También conviene hacerlo antes del sábado.
- Llevar el DNI al viaje (viaje_sevilla.txt).
- Pedir cita en el dentista (tareas.txt).

Lucía es quien envía el presupuesto al cliente el miércoles (reunion_lunes.txt). No es tarea tuya, pero te puede interesar tenerlo presente.

El archivo ideas.txt (hacer pan, ordenar fotos, curso de fotografía) solo tiene ideas sin fecha, así que no lo he incluido.

Summary: 6 model calls, 5908 tokens in total.
```

## Cómo funciona

- Líneas 9–11: `MAX_STEPS` (tope de pasos), `ONE_AT_A_TIME` (una herramienta por vuelta) y `TASK`.
- Líneas 14–24: las herramientas; ante una ruta inexistente devuelven un texto de error en vez de lanzar una excepción.
- Líneas 27–33: tabla de funciones y definiciones de herramientas.
- Líneas 41–44: el bucle; cada vuelta es una llamada y suma sus tokens.
- Líneas 46–52: si el modelo no pide herramientas, imprime la respuesta y sale.
- Líneas 54–61: si las pide, las ejecuta, imprime el «Step» y devuelve los resultados.
- Líneas 63–65: aviso si se agotan los pasos, y resumen.

## Límites y errores frecuentes

- «Stopped: reached the limit of 8 steps»: la tarea necesita más vueltas. Sube `MAX_STEPS` o acota la tarea.
- Cada vuelta reenvía el historial completo: el coste crece más rápido que el número de pasos.
- Las herramientas solo leen. Ninguna escribe ni borra.
- `Error: folder not found…`: ejecuta desde la raíz del repositorio.
