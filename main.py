#FastAPI application’s entry point. It configures the app, loads settings and machine-learning models, and defines endpoints for text summarization, image captioning, health checks, and startup tasks.

import asyncio,os, io, httpx, threading#mports async, filesystem, byte, HTTP, and thread support,where File top,Required for HTTP calls, startup tasks, file processing, and model loading
import chardet, uvicorn#Imports encoding detection and server support,where File top, Detects uploaded-text encoding and runs the server to detect uploaded text-file encoding and `uvicorn` to run the web server.

from PIL import Image# for opening and converting uploaded images.

from dotenv import load_dotenv#to load settings from a `.env` file.

from fastapi import FastAPI, Depends, HTTPException, File, UploadFile, Security#mports FastAPI components | File top | Creates routes and handles dependencies, uploads, and errors.
from fastapi.middleware.cors import CORSMiddleware#which controls browser requests from other origins.Allows browser requests from other origins

from fastapi.responses import HTMLResponse#Imports HTML response type | File top | Returns an HTML response from `/` |used for the root page.
from fastapi.security import APIKeyHeader#Imports API-key header support | File top | Reads `x-api-key` from requests
from huggingface_hub import login#Imports Hugging Face login | File top | Available for authentication with Hugging Face.
from transformers import AutoTokenizer, AutoModelForSeq2SeqLM, pipeline#Imports summarization components | File top | Loads the Hugging Face summarization pipeline
from transformers import BlipProcessor, BlipForConditionalGeneration#imports BLIP classes | File top | Available for direct image-caption model construction.
from models.caption import generate_caption #Imports caption helper | File top | Exposes a possible separate caption implementation
from models.caption import get_image_captioning_model#Imports model loader | File top | Loads the BLIP processor and model lazily.
from pydantic import BaseModel#Imports Pydantic model support | File top | Validates JSON request bodies

app = FastAPI() # Create FastAPI application | At module import | Entry point registered with Uvicorn

class TextInput(BaseModel):#Defines request-body schema | Before routes | Requests sent to text summarization must use this structure
    text: str#Requires a string named `text` | Inside `TextInput` | Ensures summarization receives text.

#  Load environment variables
load_dotenv()#Loads `.env` variables | At startup/import | Makes environment configuration available through `os.getenv()`
API_KEY = os.getenv("API_KEY")#Reads the API key | After environment loading | Used to authenticate protected requests.
ENABLE_IMAGE_CAPTIONING = os.getenv("ENABLE_IMAGE_CAPTIONING", "false").lower() == "true"#Reads and converts the feature flag | After environment loading | Enables or disables image captioning.

__huggingface__ = app#Aliases the app for Hugging Face | Module level | Stores the application reference under that name
summarizer = pipeline("summarization", model="sshleifer/distilbart-cnn-12-6")#Loads the DistilBART summarizer | Module level | Performs text summarization immediately.
processor = None# Initializes the caption processor placeholder | Module level | Allows lazy model loading.
model = None#initializes the caption model placeholder | Module level | Allows lazy model loading.

def load_captioning_model():#Declares caption-model loader | Module level | Centralizes processor and model initialization 
    global processor, model#Makes variables replaceable in this function | Inside loader | Updates module-level model objects.
    if processor is None or model is None:#Checks whether the model is unloaded | Inside loader | Avoids unnecessary repeated loading.
        processor, model = get_image_captioning_model()#Loads caption resources | Inside loader | Initializes resources only when needed.

#  Allow frontend requests (CORS)
app.add_middleware(
    CORSMiddleware,#Registers CORS middleware | After app creation | Allows frontend browsers to call the API.
    allow_origins=["*"],#Allows every origin | CORS configuration | Permits cross-origin access from any website
    allow_methods=["*"],#Allows every HTTP method | CORS configuration | Supports GET and POST requests.
    allow_headers=["*"],#Allows every request header | CORS configuration | Permits the `x-api-key` header and other headers.
)
# API Key Auth Middleware
api_key_header = APIKeyHeader(name="x-api-key", auto_error=False)#Defines API-key header extraction | Before protected routes | Reads authentication from `x-api-key`.

def verify_api_key(x_api_key: str = Security(api_key_header)):#Defines authentication dependency | Module level | Validates protected endpoint requests.
    if x_api_key != API_KEY:#Compares supplied and configured keys | Inside authentication function | Rejects missing or incorrect API keys
        raise HTTPException(status_code=401, detail="Invalid or missing API Key")#Raises an unauthorized response | On invalid authentication | Returns HTTP 401 instead of processing the request.

# Base route
@app.get("/", response_class=HTMLResponse)#Defines the root route | API routes | Registers `GET /`
async def root():#Defines the root handler | `/` | Returns basic API information.
    return """#Starts an HTML response | Root handler | Produces human-readable usage guidance.
    <h2> Image Caption + Text Summarizer API is running!</h2>#Displays API status | HTML response | Indicates that the service is running.
    <p>POST your file to <code>/summarize</code></p>#Describes file summarization | HTML response | Directs users to the older file endpoint.
    <p>POST your image to <code>/caption</code></p>#Describes image captioning | HTML response | Directs users to the caption endpoint.
    """
summarizer = pipeline("summarization", model="sshleifer/distilbart-cnn-12-6")#Loads summarizer again | Module level | Reinitializes the pipeline and replaces the prior instance.
@app.post("/summarize-text")#Defines text summarization route | API routes | Registers `POST /summarize-text`
async def summarize_text_input(input: TextInput):# Defines direct-text handler | `/summarize-text` | Receives validated JSON text.
    try:#Starts protected execution | Handler | Captures summarization failures 
        summary = summarizer(input.text[:1024])[0]["summary_text"]#Summarizes the first 1024 characters | `/summarize-text` | Limits input size and extracts summary text.
        return {"summary": summary}#Returns the summary | `/summarize-text` | Sends JSON to the client.
    except Exception as e:#Catches handler errors | `/summarize-text` | Converts failures into API responses.
        return {"error": f"Summarization failed: {str(e)}"}#Returns an error message | `/summarize-text` | Reports why summarization failed.

# Summarization endpoint
@app.post("/summarize")#Defines file summarization route | API routes | Registers `POST /summarize`
async def summarize_file(file: UploadFile = File(...)):#Defines file-upload handler | `/summarize` | Requires an uploaded file.
    try:#Starts protected execution | Handler | Captures file-reading and summarization failures.
        contents = await file.read()#Reads uploaded bytes | `/summarize` | Supplies file content for decoding.
        detected = chardet.detect(contents)#Detects encoding | `/summarize` | Identifies how uploaded text is encoded.
        encoding = detected["encoding"]#Extracts the encoding name | `/summarize` | Passes it to Python’s decoder.

        if not encoding:#Checks detection success | `/summarize` | Prevents decoding with no encoding.
            return {"error": "Could not detect file encoding"}#Returns detection failure | `/summarize` | Explains why processing stopped.

        text = contents.decode(encoding)#Converts bytes to text | `/summarize` | Produces text for the summarizer
        if not text.strip():#Checks for empty or whitespace-only text | `/summarize` | Rejects unusable uploads.
            return {"error": "Uploaded file is empty or unreadable."}#Returns empty-file error | `/summarize` | Gives the client a clear response.

        summary = summarizer(text[:1024])[0]["summary_text"]#Summarizes uploaded text | `/summarize` | Limits input and extracts the summary.
        return {"summary": summary}#Returns the summary | `/summarize` | Sends JSON to the client
    except Exception as e:#Catches handler errors | `/summarize` | Prevents an uncaught server failure.
        return {"error": f"Summarization failed: {str(e)}"}#Returns summarization failure | `/summarize` | Reports the exception text.

@app.post("/caption", dependencies=[Depends(verify_api_key)])#Defines protected caption route | API routes | Requires authentication before the handler.
async def caption_image(file: UploadFile = File(...)):#Defines image-upload handler | `/caption` | Requires an uploaded image.
    if not ENABLE_IMAGE_CAPTIONING:# Checks the feature flag | `/caption` | Avoids loading or running the model when disabled.
        return {"caption": "Image captioning is disabled on this instance."}#Returns disabled status | `/caption` | Clearly reports that the feature is unavailable.

    contents = await file.read()#Reads uploaded image bytes | `/caption` | Supplies image data to Pillow
    try:#Starts image-decoding protection | Handler | Converts image-opening errors into JSON.
        image = Image.open(io.BytesIO(contents)).convert("RGB")#Opens and normalizes the image | `/caption` | Converts upload bytes into an RGB PIL image.
    except Exception as e:#Catches image errors | `/caption` | Handles invalid or corrupt uploads
        return {"error": f"Failed to open image: {str(e)}"}#Returns image error | `/caption` | Reports image-decoding failure.

        # Lazy-load the model
    load_captioning_model()#Loads BLIP resources | `/caption` | Initializes the processor and model lazily.

    inputs = processor(image, return_tensors="pt")#Preprocesses the image | `/caption` | Converts it into PyTorch tensors.
    out = model.generate(**inputs)#Generates output tokens | `/caption` | Runs model inference.
    caption = processor.decode(out[0], skip_special_tokens=True)#Converts tokens to text | `/caption` | Produces a readable caption.

    print(" Caption generated:", caption) #Prints the result | Server logs | Provides runtime visibility.

    return {"caption": caption}#Returns the generated caption | `/caption` | Sends the caption as JSON

@app.get("/health")#Defines health route | API routes | Registers `GET /health`
def health_check():#Defines synchronous health handler | `/health` | Returns service availability.
    return {"status": "ok"}#Returns health status | `/health` | Supports deployment monitoring.

@app.on_event("startup")#Registers first startup handler | Application startup | Runs before accepting normal traffic.
def warmup_model_in_background():#Defines model warmup | Startup | Starts a background model-load task.
    if ENABLE_IMAGE_CAPTIONING:#Checks whether warmup applies | Startup | Avoids loading a disabled feature.
        threading.Thread(target=load_captioning_model, daemon=True).start()#Starts model loading in a thread | Startup | Prevents startup from blocking while BLIP loads.

@app.on_event("startup")#Registers second startup handler | Application startup | Starts the keep-alive loop.
async def keep_alive():#Defines the keepalive initializer | Startup | Runs asynchronous setup.
    async def ping_self():#Defines the recurring ping | Inside startup handler | Requests the API’s own root route
        while True:#Starts an infinite loop | Keepalive function | Keeps pinging until the process stops
            try:#Starts network-call protection | Keepalive loop | Prevents ping failures from stopping the loop
                async with httpx.AsyncClient() as client:#Creates an HTTP client | Keepalive loop | Sends an outbound HTTP request
                    await client.get("http://localhost:8000/")#Requests the root endpoint | Keepalive loop | Helps prevent service inactivity.
            except:#Handles ping exceptions | Keepalive loop | Silently ignores temporary network failures.
                pass#Allows the loop to continue
            await asyncio.sleep(60)  # ping every 60 seconds
    asyncio.create_task(ping_self())#Starts the keepalive loop | Startup handler | Runs it alongside the FastAPI process

if __name__ == "__main__":#Checks direct script execution | Bottom of file | Runs server setup only when executed directly.
    port = int(os.environ.get("PORT", 8000))#Reads the server port | Direct execution | Uses deployment configuration or port 8000
    uvicorn.run("main:app", host="0.0.0.0", port=port)#Starts Uvicorn | Direct execution | Makes the API available on the configured port.
