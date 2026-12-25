#verifies persistent Chroma vector storage using a small deterministic embedding implementation instead of an external or neural embedding model.
from app.services import vector_store#Imports the vector-store module under test. | `app/services/vector_store.py` | Gives the test access to chunk insertion, retrieval, and Chroma setup.


class KeywordEmbeddings:#Defines a deterministic embedding implementation. | Test file | Replaces an external embedding model with keyword-based vectors.
    def embed_documents(self, texts):#Defines embedding for a collection of texts. | `KeywordEmbeddings` | Chroma may call this method when adding multiple documents.
        return [self.embed_query(text) for text in texts]#Creates one vector for each supplied text. | Inside `embed_documents` | Delegates each document embedding to `embed_query`.

    def embed_query(self, text):#Defines embedding for an individual query or document. | `KeywordEmbeddings` | Creates a simple three-dimensional feature vector.
        text = text.lower()#Converts text to lowercase. | At the start of `embed_query` | Makes keyword matching case-insensitive.
        return [#Starts the keyword embedding vector. | `embed_query` | Represents each text as numerical features.
            float("python" in text),#Sets the first feature to `1.0` if text contains `"python"`. | First vector position | Allows Python-related text to be distinguished.
            float("fastapi" in text),#Sets the second feature to `1.0` if text contains `"fastapi"`. | Second vector position | Allows FastAPI-related text to be distinguished.
            float("retrieval" in text or "rag" in text),#Sets the third feature for retrieval/RAG keywords. | Third vector position | Identifies text containing `"retrieval"` or `"rag".
        ]


def test_persistent_chroma_retrieves_matching_document(tmp_path, monkeypatch):#Defines the persistence and retrieval test. | `tests/test_vector_store.py` | Uses pytest’s temporary-directory and monkeypatch fixtures. 
    monkeypatch.setenv("CHROMA_DB_PATH", str(tmp_path))#Sets the Chroma database directory to the temporary pytest directory. | Process environment | Prevents test data from polluting the repository’s real database
    monkeypatch.setattr(vector_store, "get_embeddings", KeywordEmbeddings)#Replaces `get_embeddings` with `KeywordEmbeddings`. | `vector_store.get_embeddings` | Uses deterministic local embeddings instead of an external model.
    vector_store._get_vectorstore.cache_clear()#Clears the cached vector-store instance. | `_get_vectorstore` in `vector_store` | Ensures this test creates a new store for the temporary database.
    try:#Starts the test’s exception-safe cleanup block. | Inside the test | Guarantees cached state is cleared even if an assertion fails.
        vector_store.add_chunks(#Begins adding test documents to the vector store. | `vector_store.add_chunks()` | Inserts text so it can later be retrieved.
            ["Python is a programming language", "FastAPI builds HTTP APIs"]#Supplies two test documents. | Argument to `add_chunks` | Provides one Python match and one FastAPI match.
        )

        results = vector_store.search_vector("Python", top_k=1)#Searches for the `"Python"` document and requests one result. | `vector_store.search_vector()` | Tests semantic retrieval using keyword embeddings.

        assert results[0].page_content == "Python is a programming language"#Checks that the top retrieved document is the Python document. | `results[0].page_content` | Verifies retrieval accuracy and ordering
        vector_store._get_vectorstore.cache_clear()#Clears the cached Chroma client. | `_get_vectorstore` | Forces the test to reopen the vector store instead of continuing with the old object.
        persisted_results = vector_store.search_vector("Python", top_k=1)#Searches the reopened persistent store. | `vector_store.search_vector()` | Verifies stored data survives cache reset and client recreation.
        assert persisted_results[0].page_content == results[0].page_content#Compares the persisted result with the original result. | `persisted_results[0].page_content` | Confirms the Python document remains searchable after recreation.
    finally:#Starts guaranteed cleanup code. | After the test operations | Runs cleanup regardless of success or failure.
        vector_store._get_vectorstore.cache_clear()#Clears the vector-store cache again. | `_get_vectorstore` | Prevents test-specific database state from affecting later tests. |