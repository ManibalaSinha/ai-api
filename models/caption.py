#This file lazily loads a Salesforce BLIP image-captioning model and converts uploaded image bytes into a natural-language caption. It loads the processor and model only once and returns clear runtime errors if caption generation fails.
import io# Imports Python’s io module.Where: At the module’s import section.Why: Creates an in-memory byte stream so an uploaded image can be opened without saving it to disk.
from PIL import Image#Imports PIL’s Image class.Where: At the module’s import section.Why: Opens, validates, and converts the image before processing it.
from transformers import BlipProcessor, BlipForConditionalGeneration#Imports Hugging Face’s BLIP processor and conditional generation model.Where: At the module’s import section.Why: Provides the classes needed to preprocess images and generate captions.
from functools import lru_cache# Imports lru_cache, Python’s least-recently-used cache decorator.Where: At the module’s import section.Why: Ensures the model-loading function caches its result and is not repeatedly executed.

# 🐢 Lazy-load only once
processor = None# Initializes the global processor variable to None.Where: At module scope.Why: Defers loading the processor until get_image_captioning_model() is called.
model = None# Initializes the global model variable to None.Where: At module scope.Why: Defers loading the model until get_image_captioning_model() is called.

@lru_cache()
def get_image_captioning_model():#Defines a cached function for loading the captioning processor and model.Where: After the global variables.Why: Caches the returned processor and model in memory to avoid repeated initialization.
    global processor, model#Declares that the function will modify the module-level processor and model variables.Where: At the start of get_image_captioning_model().Why: Allows previously loaded objects to be reused across function calls.
    if processor is None or model is None:#Checks whether either of the global model objects is still unloaded.Where: Inside get_image_captioning_model().Why: Prevents reloading both objects when no initialization is needed.
        processor = BlipProcessor.from_pretrained("Salesforce/blip-image-captioning-base")
        model = BlipForConditionalGeneration.from_pretrained("Salesforce/blip-image-captioning-base")#Downloads or loads the BLIP processor configuration and data from the specified model repository.Where: Inside the initialization condition.Why: Creates the preprocessing component required to prepare images for the BLIP model.
    return processor, model#Returns the processor and model as a tuple.Where: At the end of get_image_captioning_model().Why: Gives callers both objects needed for preprocessing and generation.

def generate_caption(image_bytes: bytes) -> str:#Defines a function accepting raw image bytes and returning a string caption.Where: At module scope after the model-loading function.Why: Provides the public interface for generating a caption from an uploaded image.
    try:#Starts an exception-handling block.Where: At the beginning of generate_caption().Why: Converts image or model failures into a consistent custom runtime error.
        # Load and convert image
        image = Image.open(io.BytesIO(image_bytes)).convert("RGB")#Opens the raw bytes as an image and converts it to RGB format.Where: Inside the try block.Why: Ensures the BLIP model receives a valid image with a three-channel color format.
        
        # Get captioning model
        processor, model = get_image_captioning_model()# Retrieves the cached processor and model.Where: After image conversion.Why: Makes both required captioning components available for processing.
        
        # Run captioning
        inputs = processor(image, return_tensors="pt")#Processes the image into PyTorch tensors.Where: After retrieving the processor and model.Why: Converts the PIL image into the tensor format expected by the BLIP model.
        output = model.generate(**inputs)#Passes the processed inputs to the model’s generation method.Where: Inside the caption-generation stage.Why: Generates token IDs representing the resulting image caption.
        caption = processor.decode(output[0], skip_special_tokens=True)#Decodes the first generated token sequence into plain text.Where: After model generation.Why: Removes special tokens and converts model output into a readable caption.
        
        return caption#Returns the generated caption string.Where: After decoding.Why: Provides the final result to the caller.
    except Exception:# Catches any unexpected exception and stores it in e.Where: At the end of generate_caption().Why: Converts lower-level errors into a consistent application-level exception.
        logger.exception("Caption generation failed")#Logs the message and full exception traceback.Where: Inside the except block, before the error response.Why: Lets you diagnose the failure in server logs without exposing technical details to the API caller.
        raise RuntimeError(f"Caption generation failed")#Raises a RuntimeError containing the original exception message.Where: Inside the exception handler.Why: Gives callers a clear caption-generation failure while preserving the underlying reason.
