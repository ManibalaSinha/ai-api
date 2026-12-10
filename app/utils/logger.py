#The file defines helper functions for basic application logging: recording request timing, response latency, and LLM token usage.
import time#Imports Python’s time module.Where:Used in `log_request()` and `log_response()`.Why:Records timestamps and calculates request latency.
import logging#Imports Python’s logging module.Where:Used in the module-level configuration and `log_response()`.Why:Logs request and response details in a standard format.

logging.basicConfig(level=logging.INFO)#Configures the application logger to show informational messages.Where:Applies globally to Python logging.Why:Ensures `logging.info()` output is recorded without including lower-level debug logs.

def log_request(query: str):#Defines a function that accepts a query string.Where:Called before processing a request.Why:Creates initial request metadata and starts timing.
    return {
        "query": query,
        "start_time": time.time()
    }#Returns a dictionary containing the query and start time.Where:`query` stores the submitted text; `start_time` stores the Unix timestamp.Why:Keeps request data together so it can be updated after processing.

def log_response(log_data, response: str):#Defines a function that completes response logging.Where:Called after the application generates a response.Why:Adds the response, end time, and latency to the existing request data.
    log_data["response"] = response#Stores the generated response in the request dictionary.Where:Inside `log_data`.Why:Associates the output with its corresponding query.
    log_data["end_time"] = time.time()#Records the response completion timestamp.Where:Inside `log_data`.Why:Marks when response processing ended.
    log_data["latency"] = log_data["end_time"] - log_data["start_time"]#Calculates the elapsed processing time.Where:Between the end and start timestamps stored in `log_data`.Why:Measures how many seconds the request took.

    logging.info(log_data)#Writes the complete log dictionary.Where:Through the configured Python logger.Why:Records the query, response, timestamps, and latency.
    return log_data#Returns the completed log dictionary.Where:To the caller of `log_response()`.Why:Allows the caller to inspect or reuse the logged request details.
def log_llm_usage(response):#Defines a function that extracts token usage.Where:Called after receiving an LLM response.Why:Makes prompt and completion token usage available for monitoring.
    try:#Starts guarded exception handling.Where:Around response metadata extraction.Why:Prevents missing metadata from crashing the application.
        usage = response.response_metadata.get("token_usage", {})# Retrieves token usage metadata.Where:From the LLM response’s `response_metadata`.Why:Gets token counts while safely defaulting to an empty dictionary
        return {
            "prompt_tokens": usage.get("prompt_tokens"),
            "completion_tokens": usage.get("completion_tokens")
        }#Returns prompt and completion token counts.Where:`prompt_tokens` and `completion_tokens` come from the usage dictionary.Why:Provides a simple, consistent usage result.
    except:#Catches errors during token metadata extraction.Where:Around `log_llm_usage()` metadata handling.Why:Keeps logging from breaking the main application flow.
        return {}#Returns an empty usage dictionary after an error.Where:When token metadata is missing or malformed.Why:Indicates that usage information could not be extracted.
