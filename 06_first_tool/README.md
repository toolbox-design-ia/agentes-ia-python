# 06 · Dale manos: tu primera herramienta

## Qué hace

El modelo pide leer un archivo y tu código lo hace. Es la **pieza 2** del agente: las herramientas. Una sola vuelta: el modelo pide, tú ejecutas, el modelo responde.

## Ejecútalo

Con el entorno activado, desde la carpeta principal:

```
python 06_first_tool/one_tool.py
```

## Qué debes ver

```
El modelo pide leer: 06_first_tool/notes.txt
Respuesta final: El sábado tienes la fiesta de cumpleaños de Marta. Según tus notas, tienes que comprarle un regalo, y como la fiesta es ese día, lo mejor es tenerlo listo antes.

No hay ninguna otra tarea apuntada para el sábado. El resto de las notas tiene otras fechas: la llamada al fontanero es el martes, la factura de marzo se envía antes del viernes y la reserva de mesa es para el domingo.
```

El programa lee [`notes.txt`](notes.txt) y contesta con lo que dice. El texto exacto de la respuesta puede variar.

## Cómo funciona

- Líneas 11–13: la **herramienta**. Es una función normal tuya. El modelo no lee nada: solo te pide que lo hagas.
- Líneas 16–24: la **descripción** de la herramienta. Es lo único que el modelo sabe de ella: nombre, para qué sirve y qué dato necesita (`path`).
- Líneas 26–27: primera llamada, con tu pregunta y la lista de herramientas.
- Línea 29: `stop_reason == "tool_use"` significa «quiero usar una herramienta».
- Líneas 30–36: guardas lo que dijo el modelo, ejecutas la herramienta y preparas el resultado.
- Línea 37: segunda llamada, ahora con el resultado.
- Líneas 39–41: imprimes el texto final.

## Si falla

1. **`FileNotFoundError`**: no estás en la carpeta principal. Ejecuta el programa desde ahí.
2. **No sale la línea «El modelo pide leer»**: el modelo contestó sin usar la herramienta. Ejecútalo otra vez.
3. **`KeyError: 'MODEL'`** o **401**: mira los errores de `04_first_conversation/`.
