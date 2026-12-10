#/upload/ API endpoint for uploading documents. It saves the uploaded file, extracts its text, splits the text into chunks, stores those chunks in a vector store, and returns upload details.
from fastapi import APIRouter, UploadFile, File#Imports the FastAPI components used to create an upload route and accept uploaded files.Where:on 1st line of upload file. Used by this route module.Why: APIRouter organizes endpoints, UploadFile represents an uploaded file, and File declares the file as a form input.
from app.services import embeddings, vector_store#Imports the embeddings and vector-store service modules.Where:on 2nd line of upload file. Used by the upload endpoint.Why: These modules contain the functions needed to extract text, split it into chunks, and store those chunks.
import os#Imports the operating system module.Where:on 3rd line of upload file. Used to work with file paths and directories.Why: os allows the application to create a folder and build safe file paths.
router = APIRouter()#Creates a FastAPI route group.Where:on 4th line of upload file. Registers endpoints for the upload feature.Why: Keeps the upload routes separate and allows them to be included in the main application.
UPLOAD_FOLDER = "uploaded_docs"#Defines the folder name used to store uploaded documents. Where:on 5th line of upload file. Why: It provides one shared location for saved upload files.
os.makedirs(UPLOAD_FOLDER, exist_ok=True)#Creates the upload folder if it does not exist. Where:on 6th line of upload file. Why: It ensures uploaded files have a valid destination directory.
@router.post("/")#Declares an HTTP POST endpoint at /upload.Where:on 7th line of upload file. Runs on requests that send a file to the upload URL.Why: File uploads are typically handled through POST requests.
async def upload_document(file: UploadFile = File(...)):#Defines an asynchronous endpoint handler that requires a file named file.Where:on 8th line of upload file. Executes after a valid uploaded file reaches /upload.Why: Asynchronous handling is suitable for file I/O and allows FastAPI to process uploads without blocking the event loop.
    # Save uploaded file
    file_path = os.path.join(UPLOAD_FOLDER, file.filename)#Builds the full path for the uploaded file. Where: Inside upload fn, before the file is saved. Why: It combines the upload folder name with the original filename.
    with open(file_path, "wb") as f:#Opens a destination file beneath app/uploads in binary-write mode.Where:on 11th line of upload file. Uses the uploaded file’s original filename as the destination name.Why: Creates or overwrites the saved file and prevents text encoding from altering its contents.
        f.write(await file.read())#Reads the uploaded file and writes its bytes to disk. Where: Inside the open-file block. Why: It saves the uploaded document for later text extraction.
    # Extract text (simplified for now)
    text = embeddings.extract_text(file_path)#Extracts text from the saved document. Where: Inside upload_document, after saving the file. Why: It converts the uploaded document into text that can be processed.
    # Chunk and embed
    chunks = embeddings.chunk_text(text)#Splits the extracted text into smaller chunks. Where: Inside upload_document, after text extraction. Why: Chunking makes the document easier to embed and retrieve.
    ids = vector_store.add_chunks(chunks)#Adds the text chunks to the vector store.Where:on 17th line of upload file. Calls the vector-store service.Why: Storing embeddings or chunk data allows the application to retrieve relevant document content later.

    return {"filename": file.filename, "chunks_added": len(chunks), "vector_ids": ids}#Returns a JSON response containing the filename and upload status.#Where: on last line of upload file.Sent to the client after the file is saved successfully.#Why: Confirms that the upload completed.
