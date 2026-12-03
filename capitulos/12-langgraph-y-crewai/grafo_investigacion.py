"""El ciclo buscar-validar-redactar como grafo de LangGraph, con checkpoints y aprobación humana (capítulo 12).

Los nodos son funciones simuladas para que el ejemplo se ejecute sin API: sustitúyelas
por llamadas al modelo y a tus herramientas.
Uso: python grafo_investigacion.py
"""
from typing import TypedDict

from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.types import Command, interrupt

MAX_RONDAS = 3


class Estado(TypedDict, total=False):
    pregunta: str
    fuentes: list[str]
    rondas: int
    borrador: str
    aprobado: bool


def buscar(estado: Estado) -> dict:
    ronda = estado.get("rondas", 0) + 1
    nuevas = [f"fuente {ronda}.{i}" for i in range(1, 3)]  # aquí iría la búsqueda real
    return {"fuentes": estado.get("fuentes", []) + nuevas, "rondas": ronda}


def validar(estado: Estado) -> str:
    """Arista condicional: decide el siguiente nodo a partir del estado."""
    if len(estado["fuentes"]) >= 4:
        return "redactar"
    if estado["rondas"] >= MAX_RONDAS:
        return "escalar"
    return "buscar"


def redactar(estado: Estado) -> dict:
    return {"borrador": f"Respuesta a «{estado['pregunta']}» basada en {len(estado['fuentes'])} fuentes."}


def revisar(estado: Estado) -> dict:
    # interrupt() detiene el grafo y guarda el estado hasta que alguien responde.
    decision = interrupt({"borrador": estado["borrador"], "pregunta": "¿Apruebas el borrador? (s/n)"})
    return {"aprobado": decision == "s"}


def escalar(estado: Estado) -> dict:
    return {"borrador": "No se encontraron fuentes suficientes; se pide ayuda a una persona."}


grafo = StateGraph(Estado)
grafo.add_node("buscar", buscar)
grafo.add_node("redactar", redactar)
grafo.add_node("revisar", revisar)
grafo.add_node("escalar", escalar)
grafo.add_edge(START, "buscar")
grafo.add_conditional_edges("buscar", validar, ["buscar", "redactar", "escalar"])
grafo.add_edge("redactar", "revisar")
grafo.add_edge("revisar", END)
grafo.add_edge("escalar", END)

app = grafo.compile(checkpointer=InMemorySaver())

if __name__ == "__main__":
    config = {"configurable": {"thread_id": "investigacion-1"}}
    resultado = app.invoke({"pregunta": "¿Qué es MCP?"}, config)
    print("Pausado para revisión:", resultado["__interrupt__"][0].value)
    final = app.invoke(Command(resume=input("¿Apruebas el borrador? (s/n) ").strip()), config)
    print(final)
