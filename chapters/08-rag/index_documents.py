"""Reads the PDFs in documents/, splits them into chunks and stores their embeddings in ChromaDB (chapter 8)."""
from pathlib import Path

import chromadb
import pdfplumber
import tiktoken
from dotenv import load_dotenv
from openai import OpenAI

from config import (BATCH_SIZE, CHUNK_SIZE, COLLECTION, DOCUMENTS_FOLDER, EMBEDDING_MODEL,
                    INDEX_FOLDER, OVERLAP)

load_dotenv()
tokenizer = tiktoken.get_encoding("cl100k_base")  # encoding of the text-embedding-3 models


def split_text(text: str, file: str, page: int) -> list[dict]:
    tokens = tokenizer.encode(text)
    step = CHUNK_SIZE - OVERLAP
    chunks = []
    for n, start in enumerate(range(0, max(len(tokens), 1), step)):
        piece = tokenizer.decode(tokens[start:start + CHUNK_SIZE]).strip()
        if piece:
            chunks.append({"text": piece, "file": file, "page": page, "index": n})
        if start + CHUNK_SIZE >= len(tokens):
            break
    return chunks


def read_pdf(path: Path) -> list[dict]:
    chunks = []
    with pdfplumber.open(path) as pdf:
        for number, page in enumerate(pdf.pages, start=1):
            text = page.extract_text()
            if text:  # pages that only contain images return no text
                chunks.extend(split_text(text, path.name, number))
    return chunks


def store(chunks: list[dict], collection, client: OpenAI) -> None:
    texts = [c["text"] for c in chunks]
    vectors = []
    for i in range(0, len(texts), BATCH_SIZE):
        response = client.embeddings.create(model=EMBEDDING_MODEL, input=texts[i:i + BATCH_SIZE])
        vectors.extend(d.embedding for d in response.data)
    collection.upsert(
        ids=[f"{c['file']}_p{c['page']}_c{c['index']}" for c in chunks],
        documents=texts,
        embeddings=vectors,
        metadatas=[{"file": c["file"], "page": c["page"]} for c in chunks],
    )


def main(client: OpenAI | None = None) -> None:
    client = client or OpenAI()
    collection = chromadb.PersistentClient(path=INDEX_FOLDER).get_or_create_collection(COLLECTION)
    pdfs = sorted(Path(DOCUMENTS_FOLDER).glob("*.pdf"))
    if not pdfs:
        print(f"There are no PDF files in the {DOCUMENTS_FOLDER}/ folder")
    for path in pdfs:
        chunks = read_pdf(path)
        # Delete what was indexed before for this file: if it is shorter now, no old chunks remain.
        collection.delete(where={"file": path.name})
        if chunks:
            store(chunks, collection, client)
        print(f"{path.name}: {len(chunks)} chunks")


if __name__ == "__main__":
    main()
