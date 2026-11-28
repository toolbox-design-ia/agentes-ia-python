# 07 · Déjalo trabajar solo: el bucle

## Qué hace

Un agente completo. Es `one_tool.py` con dos herramientas y un **bucle** (repetir pasos hasta acabar), la **pieza 3**. Le das una tarea, mira la carpeta `sample_folder/`, lee los archivos que necesita y te responde.

## Ejecútalo

Con el entorno activado, desde la carpeta principal: `python 07_agent_loop/agent.py`

## Qué debes ver

```
Tarea: Mira la carpeta 07_agent_loop/sample_folder y hazme una lista de lo que tengo que hacer esta semana. Indica de qué archivo sale cada cosa.
Paso 1: el modelo pide list_folder(07_agent_loop/sample_folder)
Paso 2: el modelo pide read_file(07_agent_loop/sample_folder/reunion_lunes.txt)
Paso 2: el modelo pide read_file(07_agent_loop/sample_folder/tareas.txt)
Paso 2: el modelo pide read_file(07_agent_loop/sample_folder/ideas.txt)
Paso 2: el modelo pide read_file(07_agent_loop/sample_folder/viaje_sevilla.txt)

Respuesta final:
Esta es tu lista para esta semana, ordenada por fecha:

**Con fecha**
- **Antes del jueves:** revisar el contrato. (`reunion_lunes.txt`)
- **Viernes:** pagar el seguro del coche, que vence ese día. (`tareas.txt`)
- **Sábado:** viaje a Sevilla. Tren a las 8:15 desde la estación central, y lleva el DNI. El hotel ya está reservado. (`viaje_sevilla.txt`)

**Sin fecha concreta, pero antes del viaje**
- Probar la nueva versión de la web y anotar los fallos. Es una tarea de todo el equipo. (`reunion_lunes.txt`)
- Imprimir los billetes del viaje a Sevilla. (`tareas.txt`)
- Comprar la entrada de la catedral de Sevilla. (`viaje_sevilla.txt`)
- Pedir cita en el dentista. (`tareas.txt`)

**Para otro momento**
- `ideas.txt` no tiene nada para esta semana. Son ideas sin fecha: aprender a hacer pan, ordenar las fotos del año pasado y probar un curso de fotografía.

**Para estar al tanto:** Lucía envía el presupuesto al cliente el miércoles. No es tarea tuya, pero te puede afectar. (`reunion_lunes.txt`)

Te recomiendo pagar el seguro pronto, antes de que se acerque el viaje, para no tener prisa el viernes.
```

Los pasos pueden variar: el agente decide solo cuántos archivos lee.

## Cómo funciona

- Líneas 9–10: `MAX_STEPS` es el **tope de pasos**; `TASK` es la tarea, cámbiala por la tuya.
- Líneas 13–46: las dos herramientas y su descripción. Si algo no existe, devuelven un texto de error en vez de romperse.
- Línea 52: el **bucle**. Cada vuelta es una llamada al modelo.
- Líneas 55–61: si ya no pide herramientas, imprimes su respuesta y terminas.
- Líneas 63–70: si las pide, las ejecutas, avisas por pantalla y le devuelves los resultados.
- Líneas 72–73: si se agotan los pasos, avisa y se detiene.

El agente solo lee: no puede escribir ni borrar. Prueba con una carpeta tuya.
## Si falla

1. **«Error: no existe la carpeta…»**: no estás en la carpeta principal.
2. **«Me detuve: llegué al tope de 8 pasos»**: la tarea necesitaba más vueltas. Sube `MAX_STEPS` o simplifica la tarea.
3. **`KeyError: 'MODEL'`** o **401**: mira los errores de `04_first_conversation/`.
