# AI Document Search API

A FastAPI service that indexes text and PDF documents, retrieves relevant passages from a persistent Chroma vector store, and answers questions using OpenAI models.

## Features

- Upload `.txt` and `.pdf` documents (up to 10 MB per file)
- Split extracted text into chunks and store their embeddings in Chroma
- Search indexed documents or ask questions grounded in retrieved context
- Keep the Chroma database on disk between restarts
- Expose interactive API documentation through FastAPI

## Quick start

Python 3.10 or later is recommended.

```sh
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements-rag.txt
export OPENAI_API_KEY="your-openai-api-key"
uvicorn app.main:app --host 0.0.0.0 --port 7860
```

Open [http://localhost:7860/docs](http://localhost:7860/docs) for the interactive API documentation. The root endpoint, `/`, returns a simple service status response.

 Frontend: [https://ai-by0z7njes-manibala-sinhas-projects-273c5a77.vercel.app/](https://ai-by0z7njes-manibala-sinhas-projects-273c5a77.vercel.app/)
 Backend API: [https://ai-api-6.onrender.com/](https://ai-api-6.onrender.com/)
## API

| Method | Endpoint | Description |
| --- | --- | --- |
| `POST` | `/upload/` | Upload and index a `.txt` or `.pdf` file as multipart form data with a `file` field |
| `GET` | `/search/?query=...` | Search indexed documents and return an answer with retrieved context |
| `POST` | `/ask` | Ask a question using a JSON body such as `{"query":"What does the document say?"}` |

Queries must contain 1-1,000 characters. Uploads larger than 10 MB are rejected. The RAG flow retrieves up to three chunks and limits the context sent to the language model to 1,200 tokens. If no context is retrieved, the answer is `"I don't know."`

Example:

```sh
curl -X POST http://localhost:7860/upload/ \
  -F "file=@guide.pdf"

curl -X POST http://localhost:7860/ask \
  -H "Content-Type: application/json" \
  -d '{"query":"Summarize the key points in the guide."}'

curl --get http://localhost:7860/search/ \
  --data-urlencode "query=What are the key points?"
```

## Configuration and storage

| Variable | Required | Description |
| --- | --- | --- |
| `OPENAI_API_KEY` | Yes | Used for embeddings and answer generation |
| `CHROMA_DB_PATH` | No | Chroma persistence directory; defaults to `app/data/chroma_db` |
| `LANGCHAIN_TRACING_V2` | No | Enables LangSmith tracing when configured |
| `LANGCHAIN_API_KEY` | No | LangSmith API key for tracing |
| `LANGCHAIN_PROJECT` | No | LangSmith project name; defaults to `default` |

For deployments with ephemeral filesystems, mount persistent storage and set `CHROMA_DB_PATH` to its location, or indexed documents will not survive instance replacement.

## Run with Docker

```sh
docker build -t ai-api-rag .
docker run --rm -p 7860:7860 \
  -e OPENAI_API_KEY \
  -v "$PWD/app/data/chroma_db:/app/app/data/chroma_db" \
  ai-api-rag
```

## Tests and benchmark

Run the test suite:

```sh
python -m pytest -q
```

The live benchmark sends real embedding and chat requests, may incur provider usage, and leaves its sample documents in the configured collection:

```sh
python scripts/benchmark_rag.py --base-url http://127.0.0.1:7860 --runs 3
```

## Project layout

- `app/main.py` — FastAPI application and route registration
- `app/routes/` — upload, search, and ask endpoints
- `app/services/` — text extraction, embeddings, vector storage, and RAG pipeline
- `app/data/chroma_db/` — default persistent Chroma database directory
- `tests/` — API, RAG, and vector-store tests
