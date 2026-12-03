[Español](README.md) · [English](README.en.md) · [Français](README.fr.md)

# Agentes de IA con Python: código del libro

Código de **«Agentes de IA con Python»** (Henry Ramírez Reyes, serie INTELIGENCIA ARTIFICIAL, Toolbox Design). El anexo A del libro explica cómo descargarlo, instalar las dependencias y crear las claves de API.

## Puesta en marcha

```
python -m venv .venv
# actívalo (capítulo 2) y después:
pip install -r requirements.txt
cp .env.example .env        # y rellénalo (anexo A)
```

Algunos capítulos necesitan dependencias adicionales (`requirements-*.txt`). CrewAI exige `mcp<2` y debe instalarse en un entorno aparte.

## Capítulos y proyectos

| Cap. | Carpeta |
|---|---|
| 2 · Preparar el entorno | `capitulos/02-entorno/` |
| 3 · Python mínimo | `capitulos/03-python-minimo/` |
| 4 · Primera conversación | `capitulos/04-primera-conversacion/` |
| 5 · El ciclo del agente | `capitulos/05-bucle-del-agente/` |
| 6 · Herramientas | `capitulos/06-herramientas/` |
| 7 · Memoria | `capitulos/07-memoria/` |
| 8 · RAG | `capitulos/08-rag/` |
| 9 · MCP | `capitulos/09-mcp/` |
| 10 · SDK de agentes | `capitulos/10-sdk-de-agentes/` |
| 12 · LangGraph y CrewAI | `capitulos/12-langgraph-y-crewai/` |
| 13 · Patrones de razonamiento | `capitulos/13-patrones-de-razonamiento/` |
| 14 · Planificación | `capitulos/14-planificacion/` |
| 15 · Varios agentes | `capitulos/15-varios-agentes/` |
| 16 · Evaluación | `capitulos/16-evaluacion/` |
| 17 · Seguridad | `capitulos/17-seguridad/` |
| 18 · Costes y despliegue | `capitulos/18-costes-y-despliegue/` |
| 19 · Proyecto 1: agente de investigación | `proyectos/01-agente-investigacion/` |
| 20 · Proyecto 2: automatización personal | `proyectos/02-automatizacion-personal/` |
| 21 · Proyecto 3: asistente con MCP | `proyectos/03-asistente-mcp/` |
| 22 · Mantener tus agentes vivos | `capitulos/22-mantenimiento/` |

Los archivos `test_*.py` se ejecutan con `python -m pytest -q` desde su carpeta y no necesitan claves de API.

## Licencia

MIT para el código. El texto del libro tiene todos los derechos reservados.
