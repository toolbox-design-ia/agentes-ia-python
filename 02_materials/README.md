# 02 · Descarga los materiales

## Qué hace

Te deja el repositorio en tu ordenador. No necesitas git ni cuenta de GitHub.

## Hazlo

1. Abre este enlace: <https://github.com/toolbox-design-ia/agentes-ia-python/archive/refs/heads/edicion-2.zip>
2. Se descarga un archivo ZIP. Es una carpeta comprimida.
3. Descomprímelo con doble clic (macOS) o con clic derecho → **Extraer todo** (Windows).
4. Tendrás una carpeta llamada `agentes-ia-python-edicion-2`. Muévela donde quieras, por ejemplo a Documentos.

También puedes ir a la página del repositorio, elegir **Code** → **Download ZIP**.

## Qué debes ver

Dentro de la carpeta hay estas subcarpetas:

```
agentes-ia-python-edicion-2/
├── 01_chat_vs_agent/        la idea y un agente en acción
├── 02_materials/            esta guía
├── 03_setup/                prepara tu ordenador
├── 04_first_conversation/   tu primer programa
├── 05_json_and_errors/      leer respuestas y errores
├── 06_first_tool/           tu primera herramienta
├── 07_agent_loop/           tu primer agente
├── .env.example             plantilla de tu clave
└── requirements.txt         lista de paquetes
```

El número de cada carpeta es el número del capítulo. Las carpetas 08 a 20 llegarán más adelante.

## Cómo ejecutar un programa

1. Abre una terminal **dentro de la carpeta principal** (`agentes-ia-python-edicion-2`). La guía de [`03_setup/`](../03_setup/) te explica cómo.
2. Escribe `python`, un espacio y la ruta del programa:

```
python 04_first_conversation/conversation.py
```

Siempre desde la carpeta principal, nunca desde dentro de una subcarpeta.

## Si falla

1. **No encuentro la carpeta**: la terminal no está en la carpeta principal. Escribe `cd` y la ruta de la carpeta.
2. **`python` no se reconoce**: Python no está instalado o el entorno no está activado. Sigue [`03_setup/`](../03_setup/).
3. **El ZIP no se descomprime**: vuelve a descargarlo; se cortó a medias.
