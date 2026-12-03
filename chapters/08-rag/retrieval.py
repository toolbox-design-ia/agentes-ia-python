"""Index search as an agent tool (chapter 8)."""
import chromadb
from openai import OpenAI

from config import COLLECTION, EMBEDDING_MODEL, INDEX_FOLDER

SEARCH_TOOL = {
    "name": "search_documents",
    "description": (
        "Searches the user's documents (indexed manuals, contracts, reports). "
        "Use it when the question is about the content of those documents. "
        "Returns the chunks most similar to the query, each with its file and page. "
        "If the question has several parts, run one search for each."
    ),
    "input_schema": {
        "type": "object",
        "properties": {
            "query": {"type": "string", "description": "What to look for, in natural language."},
            "n_results": {"type": "integer", "minimum": 1, "maximum": 8, "description": "Chunks to return. Default 4."},
        },
        "required": ["query"],
        "additionalProperties": False,
    },
}

_client: OpenAI | None = None
_collection = None


def search_documents(query: str, n_results: int = 4) -> str:
    global _client, _collection
    _client = _client or OpenAI()
    _collection = _collection or chromadb.PersistentClient(path=INDEX_FOLDER).get_collection(COLLECTION)

    vector = _client.embeddings.create(model=EMBEDDING_MODEL, input=[query]).data[0].embedding
    result = _collection.query(query_embeddings=[vector], n_results=n_results,
                               include=["documents", "metadatas", "distances"])
    documents = result["documents"][0]
    if not documents:
        return "The index has no chunks. Run index_documents.py first."
    blocks = [
        f"[Source: {meta['file']}, page {meta['page']} | distance {dist:.3f}]\n{text}"
        for text, meta, dist in zip(documents, result["metadatas"][0], result["distances"][0])
    ]
    return "\n\n---\n\n".join(blocks)
