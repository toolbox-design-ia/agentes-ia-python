"""Shared settings for the document index (chapter 8)."""
DOCUMENTS_FOLDER = "documents"
INDEX_FOLDER = "vector_index"
COLLECTION = "documents"
EMBEDDING_MODEL = "text-embedding-3-small"  # OpenAI; see appendix A
CHUNK_SIZE = 700     # tokens per chunk
OVERLAP = 100        # tokens shared with the previous chunk
BATCH_SIZE = 64      # chunks per embeddings request
