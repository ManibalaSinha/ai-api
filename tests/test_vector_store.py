#verifies persistent Chroma vector storage using a small deterministic embedding implementation instead of an external or neural embedding model.
from app.services import vector_store#Imports the vector-store module under test. | `app/services/vector_store.py` | Gives the test access to chunk insertion, retrieval, and Chroma setup.


class KeywordEmbeddings:#
    def embed_documents(self, texts):
        return [self.embed_query(text) for text in texts]

    def embed_query(self, text):
        text = text.lower()
        return [
            float("python" in text),
            float("fastapi" in text),
            float("retrieval" in text or "rag" in text),
        ]


def test_persistent_chroma_retrieves_matching_document(tmp_path, monkeypatch):
    monkeypatch.setenv("CHROMA_DB_PATH", str(tmp_path))
    monkeypatch.setattr(vector_store, "get_embeddings", KeywordEmbeddings)
    vector_store._get_vectorstore.cache_clear()
    try:
        vector_store.add_chunks(
            ["Python is a programming language", "FastAPI builds HTTP APIs"]
        )

        results = vector_store.search_vector("Python", top_k=1)

        assert results[0].page_content == "Python is a programming language"
        vector_store._get_vectorstore.cache_clear()
        persisted_results = vector_store.search_vector("Python", top_k=1)
        assert persisted_results[0].page_content == results[0].page_content
    finally:
        vector_store._get_vectorstore.cache_clear()
