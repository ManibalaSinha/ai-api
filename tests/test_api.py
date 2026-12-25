from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_ask(monkeypatch):
    monkeypatch.setattr("app.routes.ask.rag_pipeline", lambda query: "Python is a language.")

    response = client.post("/ask", json={"query": "What is Python?"})

    assert response.status_code == 200
    assert response.json()["answer"] == "Python is a language."
    assert response.json()["latency"] >= 0


def test_search_returns_answer_and_sources(monkeypatch):
    monkeypatch.setattr(
        "app.services.rag.query_documents",
        lambda query: ("grounded answer", ["relevant context"]),
    )

    response = client.get("/search", params={"query": "question"})

    assert response.status_code == 200
    assert response.json()["sources"] == ["relevant context"]


def test_query_length_is_bounded():
    response = client.post("/ask", json={"query": "q" * 1001})
    assert response.status_code == 422
    response = client.get("/search/", params={"query": "q" * 1001})
    assert response.status_code == 422


def test_upload_indexes_extracted_chunks(monkeypatch):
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
