# RAG service

The upload, search, and ask endpoints share a persistent Chroma collection.
Uploads accept `.txt` and `.pdf` files up to 10 MB. Chroma uses
`CHROMA_DB_PATH` when set, otherwise `app/data/chroma_db`.
Queries are limited to 1,000 characters, retrieved context to 1,200 model
tokens, and generated answers to 512 tokens.

Run locally:

```sh
pip install -r requirements-rag.txt
export OPENAI_API_KEY=...
uvicorn app.main:app --host 0.0.0.0 --port 7860
```

Build and run the container with a mounted Chroma directory:

```sh
docker build -t ai-api-rag .
docker run --rm -p 7860:7860 -e OPENAI_API_KEY \
  -v "$PWD/app/data/chroma_db:/app/app/data/chroma_db" ai-api-rag
```

Run the offline unit and Chroma persistence tests with
`python -m pytest -q`. The live benchmark uploads sample documents and reports
steady-state p50/p95 request latency, average retrieved-context tokens, and an
expected-term hit rate:

```sh
python scripts/benchmark_rag.py --base-url http://127.0.0.1:7860 --runs 3
```

The benchmark makes real embedding and chat requests, incurs provider usage,
and leaves its sample documents in the configured collection.
