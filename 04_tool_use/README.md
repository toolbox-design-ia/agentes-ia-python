# 04 · Tool use: cómo el modelo pide ejecutar una función

## Qué hace

`one_tool.py` da al modelo una herramienta, `read_file`, y resuelve una tarea en una sola vuelta: el modelo pide leer `notes.txt`, el programa lo lee y el modelo responde con el contenido. **Tool use** es el mecanismo por el que el modelo devuelve la petición de ejecutar una función, no su resultado.

## Ejecútalo

Con el entorno activo, desde la raíz del repositorio:

```
python 04_tool_use/one_tool.py
```

## Qué debes ver

El texto de la respuesta varía entre ejecuciones:

```
The model requests read_file: 04_tool_use/notes.txt
Final answer: El sábado tienes que ir a la fiesta de cumpleaños de Marta. Según tus notas, aún tienes que comprarle un regalo. Lo mejor es comprarlo antes del sábado o durante la mañana, para llegar a tiempo a la fiesta.
```

## Cómo funciona

- Líneas 11–13: la herramienta es una función normal. El modelo no lee nada.
- Líneas 16–24: la definición que recibe el modelo: nombre, descripción y esquema de argumentos (`path`). Es lo único que sabe de la herramienta.
- Líneas 26–27: primera llamada, con la tarea y la lista de herramientas.
- Línea 29: `stop_reason == "tool_use"` indica que el modelo pide una herramienta.
- Líneas 30–36: se guarda su turno, se ejecuta la función y se prepara un bloque `tool_result` con el mismo `tool_use_id`.
- Línea 37: segunda llamada, ya con el resultado. Líneas 39–41: se imprime el texto.

## Límites y errores frecuentes

- Solo hay una vuelta: si el modelo pidiera otra herramienta, el programa no la atendería. Resuelve el bucle de `05_agent_loop/`.
- `read_file` lee cualquier ruta que el modelo pida. Restringir permisos es tema del capítulo 16.
- `FileNotFoundError`: no estás en la raíz del repositorio.
- A veces el modelo responde sin pedir la herramienta; no aparece la línea «The model requests read_file». Repite la ejecución.
