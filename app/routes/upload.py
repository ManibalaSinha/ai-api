from fastapi import APIRouter, UploadFile, File#Imports the FastAPI components used to create an upload route and accept uploaded files.Where: Used by this route module.Why: APIRouter organizes endpoints, UploadFile represents an uploaded file, and File declares the file as a form input.
from app.services import embeddings, vector_store#
import os

router = APIRouter()#Creates a FastAPI route group.Where: Registers endpoints for the upload feature.Why: Keeps the upload routes separate and allows them to be included in the main application.

UPLOAD_FOLDER = "uploaded_docs"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

@router.post("/")#Declares an HTTP POST endpoint at /upload.Where: Runs on requests that send a file to the upload URL.Why: File uploads are typically handled through POST requests.
async def upload_document(file: UploadFile = File(...)):#Defines an asynchronous endpoint handler that requires a file named file.Where: Executes after a valid uploaded file reaches /upload.Why: Asynchronous handling is suitable for file I/O and allows FastAPI to process uploads without blocking the event loop.
    # Save uploaded file
    file_path = os.path.join(UPLOAD_FOLDER, file.filename)
    with open(file_path, "wb") as f:#Opens a destination file beneath app/uploads in binary-write mode.Where: Uses the uploaded file’s original filename as the destination name.Why: Creates or overwrites the saved file and prevents text encoding from altering its contents.
        f.write(await file.read())#Writes the uploaded bytes to disk.Where: Inside the open file context.Why: Persists the upload for later indexing or retrieval

    # Extract text (simplified for now)
    text = embeddings.extract_text(file_path)

    # Chunk and embed
    chunks = embeddings.chunk_text(text)
    ids = vector_store.add_chunks(chunks)

    return {"filename": file.filename, "chunks_added": len(chunks), "vector_ids": ids}#Returns a JSON response containing the filename and upload status.
#Where: Sent to the client after the file is saved successfully.
#Why: Confirms that the upload completed.
