"""Búsqueda en el índice como herramienta del agente (capítulo 8)."""
import chromadb
from openai import OpenAI

from config import CARPETA_INDICE, COLECCION, MODELO_EMBEDDINGS

HERRAMIENTA_BUSQUEDA = {
    "name": "buscar_en_documentos",
    "description": (
        "Busca en los documentos del usuario (manuales, contratos, informes indexados). "
        "Úsala cuando la pregunta trate sobre el contenido de esos documentos. "
        "Devuelve los fragmentos más parecidos a la consulta, cada uno con su archivo y página. "
        "Si la pregunta tiene varias partes, haz una búsqueda por cada una."
    ),
    "input_schema": {
        "type": "object",
        "properties": {
            "consulta": {"type": "string", "description": "Lo que hay que buscar, en lenguaje natural."},
            "n_resultados": {"type": "integer", "minimum": 1, "maximum": 8, "description": "Fragmentos a devolver. Por defecto 4."},
        },
        "required": ["consulta"],
        "additionalProperties": False,
    },
}

_cliente: OpenAI | None = None
_coleccion = None


def buscar_en_documentos(consulta: str, n_resultados: int = 4) -> str:
    global _cliente, _coleccion
    _cliente = _cliente or OpenAI()
    _coleccion = _coleccion or chromadb.PersistentClient(path=CARPETA_INDICE).get_collection(COLECCION)

    vector = _cliente.embeddings.create(model=MODELO_EMBEDDINGS, input=[consulta]).data[0].embedding
    resultado = _coleccion.query(query_embeddings=[vector], n_results=n_resultados,
                                 include=["documents", "metadatas", "distances"])
    documentos = resultado["documents"][0]
    if not documentos:
        return "No hay fragmentos en el índice. Ejecuta primero indexar.py."
    bloques = [
        f"[Fuente: {meta['archivo']}, página {meta['pagina']} | distancia {dist:.3f}]\n{texto}"
        for texto, meta, dist in zip(documentos, resultado["metadatas"][0], resultado["distances"][0])
    ]
    return "\n\n---\n\n".join(bloques)
