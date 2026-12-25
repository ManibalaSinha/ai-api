import os
import tempfile
from pathlib import Path

from fastapi import APIRouter, File, HTTPException, UploadFile

from app.services import embeddings, vector_store

router = APIRouter()
MAX_UPLOAD_BYTES = 10 * 1024 * 1024
SUPPORTED_EXTENSIONS = {".txt", ".pdf"}


@router.post("/")
async def upload_document(file: UploadFile = File(...)):
    filename = Path(file.filename or "").name
    suffix = Path(filename).suffix.lower()
    if suffix not in SUPPORTED_EXTENSIONS:
        raise HTTPException(status_code=415, detail="Only .txt and .pdf files are supported")

    contents = await file.read(MAX_UPLOAD_BYTES + 1)
    if len(contents) > MAX_UPLOAD_BYTES:
        raise HTTPException(status_code=413, detail="Uploaded file exceeds the 10 MB limit")

    with tempfile.NamedTemporaryFile(suffix=suffix, delete=False) as temporary_file:
        temporary_file.write(contents)
        file_path = temporary_file.name

    try:
        text = embeddings.extract_text(file_path)
    finally:
        os.unlink(file_path)

    if not text.strip():
        raise HTTPException(status_code=422, detail="Uploaded document contains no text")

    chunks = embeddings.chunk_text(text)
    ids = vector_store.add_chunks(chunks, source=filename)
    return {"filename": filename, "chunks_added": len(chunks), "vector_ids": ids}
