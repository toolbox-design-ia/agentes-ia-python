"""Búsqueda web con la herramienta alojada de Claude y búsqueda local opcional (capítulo 19)."""
import os
import sys
from pathlib import Path

HERRAMIENTA_WEB = {"type": "web_search_20250305", "name": "web_search"}


def buscar_web(client, subpregunta: str, max_busquedas: int = 3, bloqueados=()) -> list[dict]:
    """Busca en la web y devuelve los fragmentos que Claude cita, con su URL y título.

    Las citas de la búsqueda web vienen en los bloques de texto de la respuesta:
    cada una trae url, title y cited_text (el texto literal de la fuente)."""
    herramienta = dict(HERRAMIENTA_WEB, max_uses=max_busquedas)
    if bloqueados:
        herramienta["blocked_domains"] = list(bloqueados)
    messages = [{"role": "user", "content": (
        f"Busca información fiable para responder: {subpregunta}\n"
        "Prefiere fuentes primarias (documentación oficial, artículos, organismos). "
        "Resume en pocas frases lo que encuentres, citando las fuentes.")}]
    for _ in range(5):  # la API puede pausar un turno largo con stop_reason="pause_turn"
        respuesta = client.messages.create(model=os.environ["MODEL_FAST"], max_tokens=2048,
                                           tools=[herramienta], messages=messages)
        if respuesta.stop_reason != "pause_turn":
            break
        messages = messages + [{"role": "assistant", "content": respuesta.content}]
    citas = []
    for bloque in respuesta.content:
        for c in (getattr(bloque, "citations", None) or []):
            if c.type == "web_search_result_location":
                citas.append({"fuente": c.url, "titulo": c.title or c.url, "fragmento": c.cited_text, "tipo": "web"})
    return citas


def buscar_local(subpregunta: str, n: int = 3) -> list[dict]:
    """Usa el índice del capítulo 8 si existe en esta carpeta; si no, no devuelve nada."""
    if not Path("indice_vectorial").exists():
        return []
    sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "capitulos" / "08-rag"))
    from busqueda import buscar_en_documentos as buscar_rag  # noqa: E402  (módulo del capítulo 8)
    resultados = []
    for bloque in buscar_rag(subpregunta, n).split("\n\n---\n\n"):
        cabecera, _, texto = bloque.partition("\n")
        if cabecera.startswith("[Fuente: "):
            fuente = cabecera[len("[Fuente: "):].split(" |")[0]
            resultados.append({"fuente": fuente, "titulo": fuente, "fragmento": texto[:600], "tipo": "local"})
    return resultados
