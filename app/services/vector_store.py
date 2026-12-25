import os
from functools import lru_cache
from pathlib import Path
from uuid import uuid4

from langchain_chroma import Chroma
from langchain_core.documents import Document

from app.utils.config import get_embeddings


@lru_cache(maxsize=1)
def _get_vectorstore():
    persist_directory = os.getenv(
        "CHROMA_DB_PATH",
        str(Path(__file__).resolve().parents[1] / "data" / "chroma_db"),
    )
    return Chroma(
        collection_name="ai_api_documents",
        embedding_function=get_embeddings(),
        persist_directory=persist_directory,
    )


def add_chunks(chunks: list[str], source: str | None = None) -> list[str]:
    chunks = [chunk for chunk in chunks if chunk.strip()]
    if not chunks:
        return []

    ids = [str(uuid4()) for _ in chunks]
    metadatas = [{"source": source or "upload"} for _ in chunks]
    return _get_vectorstore().add_texts(chunks, metadatas=metadatas, ids=ids)


def search_vector(query: str, top_k: int = 3) -> list[Document]:
    if top_k < 1:
        raise ValueError("top_k must be at least 1")
    if not query.strip():
        return []

    return _get_vectorstore().similarity_search(query, k=top_k)
