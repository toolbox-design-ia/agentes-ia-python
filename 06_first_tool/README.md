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
Respuesta final: El sábado es la fiesta de cumpleaños de Marta, así que tienes que **comprar su regalo** antes de ir. En las notas no aparece ninguna otra tarea para ese día.

Otras tareas de la semana:
- **Martes:** llamar al fontanero para arreglar el grifo de la cocina.
- **Antes del viernes:** enviar la factura de marzo al cliente.
- **Domingo:** reservar mesa para cenar.

El regalo no tiene fecha límite, pero tendrás que comprarlo antes del sábado.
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
