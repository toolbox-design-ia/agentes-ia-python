"""Lee los PDF de documentos/, los trocea y guarda sus embeddings en ChromaDB (capítulo 8)."""
from pathlib import Path

import chromadb
import pdfplumber
import tiktoken
from dotenv import load_dotenv
from openai import OpenAI

from config import (CARPETA_DOCUMENTOS, CARPETA_INDICE, COLECCION, MODELO_EMBEDDINGS,
                    SOLAPAMIENTO, TAMANO_FRAGMENTO, TAMANO_LOTE)

load_dotenv()
tokenizer = tiktoken.get_encoding("cl100k_base")  # codificación de los modelos text-embedding-3


def trocear(texto: str, archivo: str, pagina: int) -> list[dict]:
    tokens = tokenizer.encode(texto)
    paso = TAMANO_FRAGMENTO - SOLAPAMIENTO
    fragmentos = []
    for n, inicio in enumerate(range(0, max(len(tokens), 1), paso)):
        trozo = tokenizer.decode(tokens[inicio:inicio + TAMANO_FRAGMENTO]).strip()
        if trozo:
            fragmentos.append({"texto": trozo, "archivo": archivo, "pagina": pagina, "indice": n})
        if inicio + TAMANO_FRAGMENTO >= len(tokens):
            break
    return fragmentos


def leer_pdf(ruta: Path) -> list[dict]:
    fragmentos = []
    with pdfplumber.open(ruta) as pdf:
        for numero, pagina in enumerate(pdf.pages, start=1):
            texto = pagina.extract_text()
            if texto:  # las páginas que solo tienen imágenes no devuelven texto
                fragmentos.extend(trocear(texto, ruta.name, numero))
    return fragmentos


def guardar(fragmentos: list[dict], coleccion, cliente: OpenAI) -> None:
    textos = [f["texto"] for f in fragmentos]
    vectores = []
    for i in range(0, len(textos), TAMANO_LOTE):
        respuesta = cliente.embeddings.create(model=MODELO_EMBEDDINGS, input=textos[i:i + TAMANO_LOTE])
        vectores.extend(d.embedding for d in respuesta.data)
    coleccion.upsert(
        ids=[f"{f['archivo']}_p{f['pagina']}_c{f['indice']}" for f in fragmentos],
        documents=textos,
        embeddings=vectores,
        metadatas=[{"archivo": f["archivo"], "pagina": f["pagina"]} for f in fragmentos],
    )


def main(cliente: OpenAI | None = None) -> None:
    cliente = cliente or OpenAI()
    coleccion = chromadb.PersistentClient(path=CARPETA_INDICE).get_or_create_collection(COLECCION)
    pdfs = sorted(Path(CARPETA_DOCUMENTOS).glob("*.pdf"))
    if not pdfs:
        print(f"No hay archivos PDF en la carpeta {CARPETA_DOCUMENTOS}/")
    for ruta in pdfs:
        fragmentos = leer_pdf(ruta)
        # Borra lo indexado antes de este archivo: si ahora es más corto, no quedan fragmentos viejos.
        coleccion.delete(where={"archivo": ruta.name})
        if fragmentos:
            guardar(fragmentos, coleccion, cliente)
        print(f"{ruta.name}: {len(fragmentos)} fragmentos")


if __name__ == "__main__":
    main()
