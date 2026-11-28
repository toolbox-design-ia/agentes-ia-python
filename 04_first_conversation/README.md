# 04 · Tu primera conversación por código

## Qué hace

Envía un mensaje al modelo y escribe su respuesta. Son 14 líneas. Es la **pieza 1** del agente: el modelo.

## Ejecútalo

Con el entorno activado, desde la carpeta principal:

```
python 04_first_conversation/conversation.py
```

## Qué debes ver

```
Un agente de IA es un sistema que percibe su entorno, toma decisiones y ejecuta acciones de forma autónoma para lograr un objetivo concreto, en lugar de limitarse a responder preguntas. Suele combinar un modelo de lenguaje con herramientas (buscadores, código, aplicaciones) y puede planificar, actuar y ajustar su comportamiento según los resultados que obtiene.
```

Tu texto no será idéntico: el modelo no responde dos veces igual.

## Cómo funciona

- Líneas 2–4: traes lo que necesitas. `anthropic` habla con el modelo; `dotenv` lee tu archivo `.env`.
- Líneas 6–7: lees la clave y el modelo del `.env` y creas el **cliente**, que es quien envía los mensajes.
- Líneas 9–13: envías tu mensaje. `max_tokens` limita la longitud de la respuesta. `role: user` dice que el mensaje es tuyo.
- Línea 14: la respuesta llega en `response.content`. Su primer elemento tiene el texto.

Prueba a cambiar el texto de la línea 12 y ejecútalo otra vez.

## Si falla

1. **`ModuleNotFoundError: No module named 'anthropic'`**: el entorno no está activado. Actívalo (guía de `03_setup/`).
2. **`KeyError: 'MODEL'`**: falta el archivo `.env` o le falta la línea `MODEL=`. Ejecuta `python 03_setup/check_setup.py`.
3. **`AuthenticationError` (401)**: tu clave no es válida. Vuelve a copiarla en `.env`.
