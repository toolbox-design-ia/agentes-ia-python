# 03 · La primera llamada al modelo: mensajes, tokens y errores

## Qué hace

- `first_call.py` envía un mensaje y muestra las partes de la respuesta: texto, `stop_reason` y tokens.
- `errors.py` provoca dos errores típicos de la API y enseña a leerlos.

Un **token** es cada fragmento en que el modelo divide el texto; es la unidad de facturación y de límite de contexto.

## Ejecútalo

Con el entorno activo, desde la carpeta principal:

```
python 03_first_call/first_call.py
python 03_first_call/errors.py
```

## Qué debes ver

`first_call.py` (el texto varía entre ejecuciones):

```
Texto: Un agente de IA es un sistema que percibe su entorno, toma decisiones y ejecuta acciones de forma autónoma para alcanzar un objetivo concreto, sin necesitar instrucciones detalladas en cada paso. A diferencia de un simple chatbot, puede planificar, usar herramientas (como buscadores, bases de datos o aplicaciones) y adaptarse según los resultados que obtiene.
stop_reason: end_turn
Tokens de entrada: 26
Tokens de salida: 144
```

`errors.py`:

```
--- Error 1: clave inválida
status_code: 401
Mensaje: Error code: 401 - {'type': 'error', 'error': {'type': 'authentication_error', 'message': 'Invalid bearer token'}, 'request_id': 'req_011ChVrs5FksAeK8hfRMHFxg'}

--- Error 2: modelo inexistente
status_code: 404
Mensaje: Error code: 404 - {'type': 'error', 'error': {'type': 'not_found_error', 'message': 'model: modelo-que-no-existe'}, 'request_id': 'req_011ChVrs67qwfrVCHidAVSvF'}

401: credenciales · 404: recurso inexistente · 429: límite de peticiones · 5xx: fallo del servidor
```

## Cómo funciona

- `first_call.py`, líneas 9–13: la llamada. `max_tokens` fija el tope de la respuesta; `messages` es la conversación, con `role: user` para tu mensaje.
- Líneas 15–18: `response.content` es una lista de bloques (el primero lleva el texto), `stop_reason` indica por qué terminó la respuesta y `usage` cuenta los tokens. Para ver el JSON entero: `print(response.model_dump_json(indent=2))`.
- `errors.py`, líneas 10–18: una función hace la llamada y, si falla, imprime el código HTTP y el mensaje. Líneas 21–25: se llama con una clave inválida y con un modelo inexistente.

## Límites y errores frecuentes

- `stop_reason: max_tokens` significa que la respuesta se cortó: sube `max_tokens`.
- `content[0]` solo es texto si el primer bloque lo es; con tool use (carpeta 04) puede ser otro tipo.
- **401**: credenciales. **404**: recurso inexistente. **429**: límite de peticiones. **5xx**: fallo del servidor. El SDK reintenta solo los dos últimos tipos.
- **400 con «límites de uso»**: límite de gasto o saldo agotado.
- `KeyError: 'MODEL'`: falta `MODEL=` en `.env`. Ejecuta `python 02_setup/check_setup.py`.
