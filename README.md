[Español](README.md) · [English](README.en.md) · [Français](README.fr.md)

# Agentes de IA con Python: código del libro

Código de **«Agentes de IA con Python»** (Henry Ramírez Reyes, serie INTELIGENCIA ARTIFICIAL, Toolbox Design). El anexo A del libro explica cómo descargarlo, instalar las dependencias y crear las claves de API.

El código es único para todas las ediciones: nombres, cadenas y comentarios están en inglés. Cada edición del libro imprime los fragmentos con los comentarios traducidos.

## Puesta en marcha

```
python -m venv .venv
# actívalo (capítulo 2) y después:
pip install -r requirements.txt
cp .env.example .env        # y rellénalo (anexo A)
```

Algunos capítulos necesitan dependencias adicionales (`requirements-*.txt`). CrewAI exige `mcp<2` y debe instalarse en un entorno virtual aparte.

## Capítulos y proyectos

| Cap. | Carpeta |
|---|---|
| 2 · Tu entorno de trabajo | `chapters/02-environment/` |
| 3 · Python mínimo para agentes | `chapters/03-minimal-python/` |
| 4 · Tu primera conversación por código | `chapters/04-first-conversation/` |
| 5 · El bucle del agente en cien líneas de Python | `chapters/05-agent-loop/` |
| 6 · Herramientas | `chapters/06-tools/` |
| 7 · Memoria | `chapters/07-memory/` |
| 8 · Consultar tus documentos con RAG | `chapters/08-rag/` |
| 9 · Conectar el agente con otros servicios mediante MCP | `chapters/09-mcp/` |
| 10 · Los SDK de agentes de Anthropic, OpenAI y Google | `chapters/10-agent-sdks/` |
| 12 · LangGraph y CrewAI | `chapters/12-langgraph-and-crewai/` |
| 13 · Patrones de razonamiento | `chapters/13-reasoning-patterns/` |
| 14 · Planificación y descomposición de tareas | `chapters/14-planning/` |
| 15 · Varios agentes trabajando juntos | `chapters/15-multi-agent/` |
| 16 · Probar y evaluar tu agente | `chapters/16-evaluation/` |
| 17 · Seguridad y control humano | `chapters/17-security/` |
| 18 · Costes, límites y puesta en marcha | `chapters/18-costs-and-deployment/` |
| 19 · Proyecto 1: agente de investigación | `projects/01-research-agent/` |
| 20 · Proyecto 2: automatización personal | `projects/02-personal-automation/` |
| 21 · Proyecto 3: asistente personal con MCP | `projects/03-mcp-assistant/` |
| 22 · Mantener tus agentes vivos | `chapters/22-maintenance/` |

Los archivos `test_*.py` se ejecutan con `python -m pytest -q` desde su carpeta y no necesitan claves de API.

## Licencia

MIT para el código. El texto del libro tiene todos los derechos reservados.
