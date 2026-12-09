# defines FastAPI endpoints that summarize text provided either directly in JSON or through a text field/file upload. It relies on an existing summarizer pipeline and includes basic error handling.
from typing import Optional#Imports Python’s Optional type utility.Where: This module’s import section.Why: Allows variables to be declared as either a specific type or None.
from fastapi import Form# Imports FastAPI’s Form dependency.Where: This module’s import section.Why: Enables the /summarize endpoint to receive text from form-data requests.
# 📄 Summarization from text input
class TextInput(BaseModel):#Defines a Pydantic request model named TextInput.Where: At module scope, before the endpoint definitions.Why: Validates and structures JSON request bodies sent to the text summarization endpoint.
    text: str#Declares a required string field named text.Where: Inside the TextInput model.Why: Ensures JSON requests contain text data for the summarizer.
@app.post("/summarize-text")# Registers an HTTP POST endpoint at /summarize-text.Where: Above the summarize_text_input function.Why: Makes the endpoint available to clients that send JSON text requests.
async def summarize_text_input(input: TextInput):#Defines an asynchronous endpoint function accepting a TextInput object.Where: Directly after the route decorator.Why: Allows FastAPI to process the JSON body without blocking the server’s event loop.
    try:#Begins an exception-handling block.Where: At the start of summarize_text_input.Why: Converts summarization failures into controlled API error responses instead of uncaught exceptions.
        summary = summarizer(input.text[:1024])[0]["summary_text"]#Calls summarizer with the first 1,024 characters of the input and extracts the first result’s summary_text.Where: Inside the text endpoint’s try block.Why: Produces a summary while limiting input length to reduce processing cost and respect model limits.
        return {"summary": summary}#Returns a JSON-compatible dictionary containing the generated summary.Where: After the summarization call.Why: Gives API callers a consistent successful response format.
    except Exception:#Returns a JSON-compatible dictionary containing the generated summary.Where: After the summarization call.Why: Gives API callers a consistent successful response format.
        logger.exception("Summarization failed")#Logs the message and full exception traceback.Where: Inside the except block, before the error response.Why: Lets you diagnose the failure in server logs without exposing technical details to the API caller.
        return {"error": f"Summarization failed"}#Returns a dictionary describing the summarization failure.Where: Inside the exception handler.Why: Provides callers with an error message while FastAPI normally serializes the dictionary
    
@app.post("/summarize")#Registers a POST endpoint at /summarize.Where: Before summarize_input.Why: Allows clients to summarize text or uploaded files through a single endpoint.
async def summarize_input(#Begins the asynchronous function that handles /summarize.Where: Below the /summarize route decorator.Why: Supports file and form processing in a non-blocking function.
    file: Optional[UploadFile] = File(None),#Declares an optional uploaded file parameter.Where: In the summarize_input function signature.Why: Allows requests to upload a file while keeping the parameter optional.
    text: Optional[str] = Form(None)#Declares an optional text field submitted through form data.Where: In the summarize_input function signature.Why: Allows clients to submit text instead of or alongside a file.
):
    try:# Opens the endpoint’s main exception-handling block.Where: Immediately after the function signature.Why: Ensures invalid input and processing failures are handled consistently.
        if file:#Checks whether a file was included in the request.Where: Inside the /summarize endpoint’s try block.Why: Determines whether the endpoint should read text from an uploaded file rather than the form field.
            contents = await file.read()#Asynchronously reads all bytes from the uploaded file.Where: Inside the if file branch.Why: Retrieves the file contents before encoding detection and decoding.
            # Detect encoding to handle binary/text properly
            import chardet# Locally imports the chardet encoding-detection library.Where: Inside the file-processing branch.Why: Detects the probable character encoding of uploaded text.
            encoding = chardet.detect(contents)['encoding']#Detects the uploaded content’s likely text encoding.Where: Immediately after importing chardet.Why: Helps prevent decoding errors and incorrect characters from binary or non-UTF-8 text files.
            text = contents.decode(encoding or "utf-8")#Decodes file bytes into a Python string using the detected encoding or UTF-8 fallback.Where: After encoding detection.Why: Converts uploaded file bytes into text accepted by the summarization pipeline.

        if not text:# Checks whether no text was supplied by either form data or file.Where: After file processing.Why: Prevents the endpoint from sending empty input to the summarization model.
            raise HTTPException(status_code=400, detail="No text or file provided for summarization.")#Raises a FastAPI HTTP 400 exception.Where: Inside the missing-input condition.Why: Clearly tells the client that no summarization input was provided.

        summary = summarizer(text[:1024])[0]["summary_text"]#Summarizes at most the first 1,024 characters of the resolved text.Where: After input validation.Why: Produces a summary while limiting model input size and processing cost.
        return {"summary": summary}#Returns the generated summary in a dictionary.Where: After successful summarization.Why: Provides a consistent success response for text and file requests.
    
    except Exception:#Catches all unexpected errors raised by file decoding or summarization.Where: At the end of the /summarize function.Why: Prevents uncaught server exceptions and returns a structured API response.
        logger.exception("Summarization failed")#Logs the message and full exception traceback.Where: Inside the except block, before the error response.Why: Lets you diagnose the failure in server logs without exposing technical details to the API caller.
        return JSONResponse(status_code=500, content={"error": f"Summarization failed"})# Returns an HTTP 500 JSON response containing an error description.Where: Inside the /summarize exception handler.Why: Reports server-side summarization failures with an explicit status code.
