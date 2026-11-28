# 05 · Entiende lo que te devuelve (JSON y errores)

## Qué hace

- `show_response.py` imprime la respuesta completa y señala las partes que importan.
- `break_it.py` provoca dos errores a propósito para que aprendas a leerlos.

El **JSON** es la forma en que el modelo devuelve los datos: nombres con su valor, entre llaves.

## Ejecútalo

Con el entorno activado, desde la carpeta principal:

```
python 05_json_and_errors/show_response.py
python 05_json_and_errors/break_it.py
```

## Qué debes ver

`show_response.py` imprime primero el JSON completo (está en [`example_output.txt`](example_output.txt)) y después este resumen:

```
=== Las partes que importan ===
Texto de la respuesta (content): Azul, porque me recuerda a la calma del cielo despejado y la inmensidad del mar, donde parece que los pensamientos se aclaran.
Por qué se detuvo (stop_reason): end_turn
Tokens que enviaste (usage.input_tokens): 23
Tokens que recibiste (usage.output_tokens): 52
```

`break_it.py`:

```
--- Error 1: clave falsa
Código del error (status_code): 401
Mensaje de Anthropic: Error code: 401 - {'type': 'error', 'error': {'type': 'authentication_error', 'message': 'Invalid bearer token'}, 'request_id': 'req_011ChVk8c7FK4iwnW1AGQ5LP'}

--- Error 2: modelo inventado
Código del error (status_code): 404
Mensaje de Anthropic: Error code: 404 - {'type': 'error', 'error': {'type': 'not_found_error', 'message': 'model: modelo-que-no-existe'}, 'request_id': 'req_011ChVk8cxb84AzUji5ufBWd'}

Regla rápida: 401 = tu clave no vale · 404 = no existe lo que pides
429 = vas demasiado rápido · 500 o más = el fallo es de Anthropic
```

## Cómo funciona

- `show_response.py`, líneas 15–23: imprime el JSON y saca cuatro partes. `content` es el texto, `stop_reason` dice por qué paró (`end_turn` = terminó), `usage` cuenta los **tokens** (trocitos de texto que se cobran).
- `break_it.py`, líneas 10–25: una función hace la llamada y, si hay error, muestra su código y su mensaje. La llamamos dos veces, cada una con un fallo.

Cómo leer un error: mira primero el número. **401** tu clave no vale · **404** no existe lo que pides · **429** vas demasiado rápido · **500 o más** el fallo es de Anthropic.

## Si falla

1. **`KeyError: 'MODEL'`**: falta `MODEL=` en `.env`. Ejecuta `python 03_setup/check_setup.py`.
2. **Error 2 de `break_it.py` también dice 401**: tu clave real no es válida. Arregla eso primero.
3. **Error 400 que habla de límites de uso o de saldo**: revisa tu saldo y tu límite en la consola de Anthropic.
