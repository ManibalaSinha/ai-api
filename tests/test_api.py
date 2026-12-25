#tests FastAPI HTTP behavior using `TestClient`. It verifies responses for `/ask`, `/search`, query limits, uploads, file-name normalization, and unsupported file types.

from fastapi.testclient import TestClient#Imports FastAPI’s test HTTP client. | Test file | Sends simulated requests without starting a real server.
from app.main import app#Imports the FastAPI application. | `app/main.py` | Tests the real application and registered routes.

client = TestClient(app)#Creates a test client for the app. | Module level | Reuses the client in every test.


def test_ask(monkeypatch):#Defines the `/ask` endpoint test. | `tests/test_api.py` | Checks that asking a question returns the correct answer and latency.
    monkeypatch.setattr("app.routes.ask.rag_pipeline", lambda query: "Python is a language.")
#Replaces `rag_pipeline` with a deterministic function. | `app/routes/ask.py` | Avoids a real RAG or AI call during testing.
    response = client.post("/ask", json={"query": "What is Python?"})#Sends a POST request containing a JSON query. | `/ask` endpoint | Tests request handling and response generation.
    assert response.status_code == 200#Asserts the request was successful. | HTTP response | Verifies `/ask` returns HTTP status `200`.
    assert response.json()["answer"] == "Python is a language."#Checks the returned answer field. | JSON response | Confirms the mocked RAG answer reaches the client.
    assert response.json()["latency"] >= 0#Checks latency is not negative. | JSON response | Confirms a valid, non-negative processing duration.

def test_search_returns_answer_and_sources(monkeypatch):#Defines the search endpoint test. | `tests/test_api.py` | Checks that `/search` returns an answer and source context.
    monkeypatch.setattr(#Begins replacing a search dependency. | Inside the test | Makes RAG output deterministic.
        "app.services.rag.query_documents",#Identifies the function to replace. | `app/services/rag.py` | Prevents real document retrieval and LLM calls.
        lambda query: ("grounded answer", ["relevant context"]),#Returns a fixed answer and source list. | Mocked `query_documents` | Supplies predictable test output.
    )

    response = client.get("/search", params={"query": "question"})#Sends a GET search request. | `/search` endpoint | Tests query parameter handling.
    assert response.status_code == 200#Asserts the search succeeded. | HTTP response | Verifies `/search` returns HTTP `200`.
    assert response.json()["sources"] == ["relevant context"]#Checks the returned source list. | JSON response | Confirms source context is passed to the API consumer. 


def test_query_length_is_bounded():#Defines the query-length validation test. | `tests/test_api.py` | Checks that excessively long queries are rejected.
    response = client.post("/ask", json={"query": "q" * 1001})#Sends an `/ask` query containing 1,001 characters. | `/ask` endpoint | Tests the upper query-length constraint.
    assert response.status_code == 422#Asserts FastAPI validation failed. | HTTP response | `422` means the request payload did not satisfy validation.
    response = client.get("/search/", params={"query": "q" * 1001})#Sends an overlong query to `/search/`. | `/search/` endpoint | Tests the search route’s query-length validation.
    assert response.status_code == 422#| Asserts `/search/` rejects the query. | HTTP response | Prevents oversized search input.


def test_upload_indexes_extracted_chunks(monkeypatch):#Defines the successful upload test. | `tests/test_api.py` | Checks extraction, chunking, indexing, and response metadata
    monkeypatch.setattr("app.routes.upload.embeddings.extract_text", lambda path: "document text")
    monkeypatch.setattr("app.routes.upload.embeddings.chunk_text", lambda text: [text])
    monkeypatch.setattr("app.routes.upload.vector_store.add_chunks", lambda chunks, source: ["id-1"])

    response = client.post(
        "/upload/",
        files={"file": ("../../guide.txt", b"document text", "text/plain")},
    )

    assert response.status_code == 200
    assert response.json()["filename"] == "guide.txt"
    assert response.json()["chunks_added"] == 1


def test_upload_rejects_unsupported_file():
    response = client.post(
        "/upload/",
        files={"file": ("guide.exe", b"not supported", "application/octet-stream")},
    )

    assert response.status_code == 415
