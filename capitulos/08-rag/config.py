"""Configuración compartida del índice de documentos (capítulo 8)."""
CARPETA_DOCUMENTOS = "documentos"
CARPETA_INDICE = "indice_vectorial"
COLECCION = "documentos"
MODELO_EMBEDDINGS = "text-embedding-3-small"  # OpenAI; ver anexo A
TAMANO_FRAGMENTO = 700   # tokens por fragmento
SOLAPAMIENTO = 100       # tokens compartidos con el fragmento anterior
TAMANO_LOTE = 64         # fragmentos por petición de embeddings
