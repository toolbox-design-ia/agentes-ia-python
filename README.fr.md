[Español](README.md) · [English](README.en.md) · [Français](README.fr.md)

# Agents d'IA avec Python : code du livre

Code de **« Agentes de IA con Python »** (Henry Ramírez Reyes, série INTELIGENCIA ARTIFICIAL, Toolbox Design). L'annexe A du livre explique comment le télécharger, installer les dépendances et créer les clés d'API.

Le code est commun à toutes les éditions : noms, chaînes et commentaires sont en anglais. Chaque édition du livre imprime les fragments avec les commentaires traduits.

## Mise en route

```
python -m venv .venv
# active-le (chapitre 2), puis :
pip install -r requirements.txt
cp .env.example .env        # et complète-le (annexe A)
```

Certains chapitres ont besoin de dépendances supplémentaires (`requirements-*.txt`). CrewAI exige `mcp<2` et doit être installé dans un environnement virtuel séparé.

## Chapitres et projets

| Chap. | Dossier |
|---|---|
| 2 · Ton environnement de travail | `chapters/02-environment/` |
| 3 · Le Python minimal pour les agents | `chapters/03-minimal-python/` |
| 4 · Ta première conversation en code | `chapters/04-first-conversation/` |
| 5 · La boucle de l'agent en cent lignes de Python | `chapters/05-agent-loop/` |
| 6 · Outils | `chapters/06-tools/` |
| 7 · Mémoire | `chapters/07-memory/` |
| 8 · Interroger tes documents avec RAG | `chapters/08-rag/` |
| 9 · Connecter l'agent à d'autres services avec MCP | `chapters/09-mcp/` |
| 10 · Les SDK d'agents d'Anthropic, OpenAI et Google | `chapters/10-agent-sdks/` |
| 12 · LangGraph et CrewAI | `chapters/12-langgraph-and-crewai/` |
| 13 · Schémas de raisonnement | `chapters/13-reasoning-patterns/` |
| 14 · Planification et décomposition des tâches | `chapters/14-planning/` |
| 15 · Plusieurs agents qui travaillent ensemble | `chapters/15-multi-agent/` |
| 16 · Tester et évaluer ton agent | `chapters/16-evaluation/` |
| 17 · Sécurité et contrôle humain | `chapters/17-security/` |
| 18 · Coûts, limites et mise en service | `chapters/18-costs-and-deployment/` |
| 19 · Projet 1 : agent de recherche | `projects/01-research-agent/` |
| 20 · Projet 2 : automatisation personnelle | `projects/02-personal-automation/` |
| 21 · Projet 3 : assistant personnel avec MCP | `projects/03-mcp-assistant/` |
| 22 · Garder tes agents en vie | `chapters/22-maintenance/` |

Les fichiers `test_*.py` se lancent avec `python -m pytest -q` depuis leur dossier et n'ont pas besoin de clés d'API.

## Licence

MIT pour le code. Le texte du livre est protégé, tous droits réservés.
