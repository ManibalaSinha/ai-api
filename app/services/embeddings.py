#for processing documents and converting text into OpenAI embeddings.**Extract text** from `.txt` and `.pdf` files via `extract_text()`.**Split documents** into smaller, word-based chunks via `chunk_text()`.**Generate embedding vectors** for text chunks using OpenAI’s `text-embedding-3-small` model via `embed_text().It supports document indexing or semantic search, where extracted text is chunked, embedded, stored as vectors, and later compared to query embeddings.
import os#Imports Python’s operating-system interface module.Where: on 1st line of embeddings file.This module is used at the top of the file and inside extract_text().Why: It provides file-path manipulation, environment-variable access, and platform-independent path handling.
from typing import List#Imports the List type annotation.Where: on 2nd line of embeddings file. Used in chunk_text() and embed_text() return types.Why: Makes the function contracts clearer by indicating that each function returns a list.
from openai import OpenAI#Imports the official OpenAI Python client class.Where: on 3rd line of embeddings file. Used to create the global client instance.Why: Allows the application to call OpenAI APIs for embedding generation.
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))#Creates a global OpenAI API client.Where: on 4th line of embeddings file. Initialized when this Python module is imported, then reused by embed_text().Why: Centralizes authentication and avoids creating a new API client for every embedding request. os.getenv("OPENAI_API_KEY") reads the API key from the environment rather than hardcoding it in the source.
def extract_text(file_path: str) -> str:#Declares a function that receives a file path and returns its text content.Where: on 5th line of embeddings file. Used wherever uploaded or stored .txt or .pdf files need to be converted into text for chunking and embedding.Why: Normalizes both supported document formats into one plain-text string.
    """
    Simplified: extract text from PDF or TXT#Provides a docstring describing the function.Where: on 7th line of embeddings file. Attached to extract_text().Why: Documents the function’s purpose and intended behavior for developers and automated documentation tools.
    """
    ext = os.path.splitext(file_path)[1].lower()#Extracts the file extension and converts it to lowercase.Where: on 9th line of embedding file. It is the first operation in extract_text().Why: Determines whether the file is supported and makes extension matching case-insensitive.
    text = ""#Initializes an empty string to hold extracted text.Where: on 10 line of embedding file. Used by both the text-file and PDF branches below.Why: Gives the function a single output variable regardless of file type.

    if ext == ".txt":#Checks whether the file has a .txt extension.Where: on 12 line of embedding file. Begins the plain-text file handling branch.Why: Routes .txt files through Python’s built-in text-reading logic.
        with open(file_path, "r", encoding="utf-8") as f:#Opens the file in read mode using UTF-8 encoding.Where: Inside the .txt branch.Why: UTF-8 safely reads standard Unicode text while the context manager ensures the file closes automatically.
            text = f.read()#Reads the entire text-file contents into text.Where: Inside the open-file context.Why: Loads the document so it can be processed by later chunking and embedding functions.
    elif ext == ".pdf":#Checks whether the file has a .pdf extension.Where: on line of embedding file. Begins the PDF handling branch.Why: Routes PDF files through PDF-specific parsing.
        from PyPDF2 import PdfReader#Imports PdfReader inside the function.Where: Inside the PDF branch.Why: Loads the PDF dependency only when PDF extraction is requested, avoiding unnecessary imports for text-only usage.
        reader = PdfReader(file_path)#Creates a PDF reader object for the supplied file.Where: Immediately before page iteration.Why: Provides access to the PDF’s pages and metadata.
        for page in reader.pages:#Iterates through every page in the PDF.Where: on line of embedding file. The PDF extraction branch.Why: Text extraction is performed one page at a time.
            text += page.extract_text() + "\n"#Extracts text from the current page and appends it to text, followed by a newline.Where: on line of embedding file. Repeated once for each PDF page.Why: Builds one continuous text string and separates page content with line breaks. Extracted text may be None depending on PDF content, which could require additional handling.
    else:#Handles every extension that is neither .txt nor .pdf.Where: on  line of embedding file. Final branch of extract_text().Why: Prevents the program from silently processing unsupported documents.
        raise ValueError("Unsupported file type")#Raises a ValueError describing the unsupported extension.Where: on line of embedding file.The unsupported-file branch.Why: Gives the caller a clear error instead of returning an incorrectly empty or partial result.
    return text#Returns the complete extracted text.Where:at End of extract_text().Why: Supplies plain text to the calling code for chunking and embedding.

def chunk_text(text: str, chunk_size: int = 500) -> List[str]:#Declares a function that divides text into chunks of a maximum default size of 500 words.Where: Used after text extraction and before embedding API calls.Why: Large documents may exceed model input limits or may need to be processed in smaller sections.
    """
    Simple chunking by words#Documents the function’s behavior.Where:on line of embedding file. Attached to chunk_text().Why: Clarifies that splitting is based on whitespace-separated words rather than characters or sentences.
    """
    words = text.split()#Converts the text into a list of words.Where:on line of chunk_text().Why: Allows fixed-size grouping by word count instead of uncertain character boundaries.
    chunks = []#Creates an empty list for the resulting chunks.Where: Before the chunk-building loop.Why: Stores each generated text segment for the return value.
    for i in range(0, len(words), chunk_size):#Iterates over word indices in increments of chunk_size.Where: Surrounds the chunk-building operation.Why: Produces non-overlapping groups of approximately chunk_size words.
        chunks.append(" ".join(words[i:i+chunk_size]))#Joins the current word slice back into a string and adds it to chunks.Where: Inside the loop.Why: Converts each word slice into a text chunk suitable for embedding. The final chunk may contain fewer words.
    return chunks#Returns all generated text chunks.Where: End of chunk_text().Why: Allows the caller to embed every section independently and store or search the results.

def embed_text(text: str) -> List[float]:#Declares a function that converts text into a numeric embedding vector.Where: on line of embedding file. Called for an extracted document chunk or any text that needs semantic representation.Why: Embeddings enable vector storage and similarity-based retrieval.
    """
    Generate embeddings using OpenAI#Documents the purpose of embed_text().Where:on line of embedding file. Attached to the function.Why: Makes clear that this function is responsible for external embedding generation.
    """
    response = client.embeddings.create(#Calls the OpenAI Embeddings API with the supplied text.Where: on line of embedding file. The response is assigned to response and then used to extract the returned vector.Why: Delegates semantic vector generation to OpenAI’s text-embedding-3-small model.
        input=text,#Sends text as the API request’s input.Where: Inside client.embeddings.create().Why: Specifies exactly what content should be converted into an embedding.
        model="text-embedding-3-small"#Selects OpenAI’s text-embedding-3-small embedding model.Where: Inside the embedding API request.Why: Produces a compact vector representation for storage and similarity search.
    )
    return response.data[0].embedding#Extracts the first returned embedding vector and returns it.Where: At the end of embed_text().Why: OpenAI returns the result in a response collection, while the application needs only the numeric embedding list.
