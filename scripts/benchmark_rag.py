#for a running RAG API. It:- Uploads three known documents.- Warms the server and vector store.- Sends several search queries.- Measures latency, returned context size, and expected-term hit rate.- Prints a JSON benchmark report
import argparse#Imports command-line argument support. | Standard library | Reads `--base-url` and `--runs`.
import json#Imports JSON utilities. | Standard library | Parses HTTP responses and formats final results.
import math#Imports mathematical functions. | Standard library | Calculates percentile indexes.
import statistics#Imports statistical functions. | Standard library | Calculates median and average values.
import time#Imports time utilities. | Standard library | Measures HTTP request latency.
import uuid#Imports UUID generation. | Standard library | Creates a unique multipart upload boundary.
from urllib.error import HTTPError, URLError#Imports HTTP/network error types. | Standard library | Converts request failures into benchmark errors.
from urllib.parse import urlencode#Imports query-string encoding. | Standard library | Safely escapes search terms in URLs.
from urllib.request import Request, urlopen#Imports HTTP request primitives. | Standard library | Sends GET and POST requests without external libraries.
import tiktoken#Imports tokenization support. | Python package | Measures source-text size in model tokens.
ENCODING = tiktoken.encoding_for_model("gpt-4o-mini")#Loads the GPT-4o Mini tokenizer. | Module level | Counts context tokens consistently with the RAG model.
CORPUS = [#Starts the benchmark document list. | Module level | Defines documents to upload before benchmarking.
    (
        "Python is a high-level programming language used for automation, "
        "data analysis, and application development."#Creates the complete Python document. | `CORPUS[0]` | Adds a known Python document for retrieval testing.
    ),
    (
        "FastAPI is a Python web framework for building HTTP APIs with "
        "request validation and asynchronous endpoint support."#Creates the complete FastAPI document. | `CORPUS[1]` | Adds a known framework document.
    ),
    (
        "Retrieval-augmented generation (RAG) retrieves relevant document "
        "chunks and provides them as context to a language model."#Creates the complete RAG document. | `CORPUS[2]` | Adds a known RAG document.
    ),
]
WORKLOADS = [#Starts benchmark query definitions. | Module level | Defines each query and expected source term
    ("language", "What is Python used for?", "Python"),#Defines the Python workload. | `WORKLOADS[0]` | Tests Python retrieval using the expected term `"Python
    ("framework", "Which framework builds Python HTTP APIs?", "FastAPI"),#Defines the FastAPI workload. | `WORKLOADS[1]` | Tests FastAPI retrieval.
    ("rag", "How does retrieval-augmented generation ground answers?", "RAG"),#Defines the RAG workload. | `WORKLOADS[2]` | Tests RAG document retrieval.
]


def request_json(url, method="GET", data=None, headers=None):#Defines a JSON HTTP helper. | Module level | Centralizes GET/POST request and JSON response handling.
    request = Request(url, data=data, headers=headers or {}, method=method)#Constructs an HTTP request. | `request_json` | Applies URL, method, body, and headers.
    with urlopen(request, timeout=120) as response:#Sends the request with a 120-second timeout. | `request_json` | Waits for the API while preventing indefinite hangs.
        return json.loads(response.read())#Decodes the HTTP body into a Python object. | `request_json` | Converts JSON API responses into dictionaries.

def upload_text(base_url, filename, text):#Defines a text-upload helper. | Module level | Sends plain text to `/upload/` as multipart form data
    boundary = f"rag-benchmark-{uuid.uuid4().hex}"#Creates a unique multipart boundary. | `upload_text` | Prevents collisions and separates multipart sections
    body = (#Begins constructing the raw HTTP multipart body. | `upload_text` | Builds the binary upload payload manually.
        f"--{boundary}\r\n"#Starts the first multipart section. | Request body | Marks the beginning of file content.
        f'Content-Disposition: form-data; name="file"; filename="{filename}"\r\n'#Declares the uploaded form field and filename. | Multipart header | Makes FastAPI read it as a file named `file`.
        "Content-Type: text/plain\r\n\r\n"#Sets the uploaded file’s media type and ends headers. | Multipart header | Identifies the content as plain text.
    ).encode() + text.encode() + f"\r\n--{boundary}--\r\n".encode()#Converts headers/text to bytes and adds the closing boundary. | Multipart body | Produces a valid binary form-data request.
    request_json(#| Sends the completed multipart body. | `upload_text` | Uses the shared JSON HTTP helper.
        f"{base_url}/upload/",#Targets the upload endpoint. | Running API | Sends benchmark documents to `/upload/`.
        method="POST",#Uses HTTP POST. | `/upload/` | Upload is an HTTP file-submission operation.
        data=body,#Supplies the multipart payload. | HTTP request | Sends the benchmark text to the server.
        headers={"Content-Type": f"multipart/form-data; boundary={boundary}"},#Supplies multipart request metadata. | HTTP request header | Tells FastAPI how to parse the uploaded file.
    )


def percentile(values, percentile_value):#Defines percentile calculation. | Module level | Computes a nearest-rank percentile.
    ordered = sorted(values)#Sorts latency values ascending. | `percentile` | Percentiles require ordered numeric values.
    return ordered[max(0, math.ceil(percentile_value * len(ordered)) - 1)]#Finds the corresponding ordered sample. | `percentile` | Returns the nearest-rank percentile, with a zero-index minimum.

def main():#Defines the benchmark entry function. | Module level | Coordinates arguments, uploads, warm-up, tests, and output.
    parser = argparse.ArgumentParser(description="Benchmark the running RAG API.")#Creates a command-line parser. | `main` | Documents the script’s purpose in `--help`.
    parser.add_argument("--base-url", default="http://127.0.0.1:7860")#Defines the API base URL option. | Argument parser | Allows benchmarking another host or port
    parser.add_argument("--runs", type=int, default=3)#Defines the number of repetitions. | Argument parser | Defaults to three samples per workload.
    args = parser.parse_args()# Reads command-line arguments. | `main` | Produces `args.base_url` and `args.runs`.
    if args.runs < 1:#Checks for a valid run count. | `main` | Prevents dividing by zero or running an empty benchmark.
        parser.error("--runs must be at least 1")#Stops with a clear CLI error. | Argument parser | Enforces at least one benchmark repetition.
    base_url = args.base_url.rstrip("/")#Removes trailing slashes. | `main` | Ensures endpoint paths are not duplicated.
    try:#Starts network-operation error handling. | `main` | Converts HTTP/network failures into a clear process exit.
        for index, text in enumerate(CORPUS):#Iterates over documents with indexes. | Upload setup | Generates unique benchmark filenames.
            upload_text(base_url, f"benchmark-{index}.txt", text)#Uploads one benchmark document. | `/upload/` | Indexes all three known documents for retrieval.
        # Warm the model and vector store; report steady-state request metrics.#Describes the warm-up phase. | Source comment | Clarifies that the next request is intentionally excluded from results.
        request_json(# Sends a warm-up search. | `main` | Initializes server, model, and vector-store state.
            f"{base_url}/search?{urlencode({'query': WORKLOADS[0][1]})}"#Builds the warm-up URL. | `/search` | Queries for the Python workload once before measured runs.
        )

        results = {}#Creates the report dictionary. | `main` | Stores metrics by workload name.
        for name, query, expected_term in WORKLOADS:#Iterates through every benchmark workload. | `main` | Processes name, question, and expected source term.
            latencies = []#| Creates a latency list. | Current workload | Collects one latency per repetition.
            context_tokens = []#Creates a context-token list. | Current workload | Collects source-text token counts.
            hits = 0#Initializes the expected-term hit counter. | Current workload | Tracks whether retrieval returned the expected term.
            for _ in range(args.runs):#Repeats the workload. | Current workload | Produces statistical measurements across runs.
                started = time.perf_counter()#Records a high-resolution start time. | Timing measurement | Measures elapsed request time with minimal clock overhead.
                response = request_json(#Performs a measured search request. | `/search/` | Sends the benchmark question to the running API.
                    f"{base_url}/search/?{urlencode({'query': query})}"#Builds the measured search URL. | `/search/` | Sends the encoded question with a trailing slash.
                )
                latencies.append((time.perf_counter() - started) * 1000)#Records elapsed milliseconds. | `latencies` | Measures and stores end-to-end search latency.
                sources = response.get("sources") or []#Reads sources, defaulting to an empty list. | API response | Handles missing or empty source data safely.
                source_text = "\n".join(sources)#Joins all source strings. | `source_text` | Creates one continuous string for token and term checks.
                context_tokens.append(len(ENCODING.encode(source_text)))#Counts and stores source tokens. | `context_tokens` | Measures returned context size.
                hits += expected_term.lower() in source_text.lower()#Adds `1` for a hit or `0` for a miss. | `hits` | Performs a case-insensitive expected-term check.

            results[name] = {#Starts metrics for this workload. | `results` | Stores benchmark output using the workload name as the key.
                "latency_ms_p50": round(statistics.median(latencies), 2),#Calculates median latency. | Metrics dictionary | Reports p50 in milliseconds, rounded to two decimals.
                "latency_ms_p95": round(percentile(latencies, 0.95), 2),#Calculates the 95th percentile latency. | Metrics dictionary | Shows the slower-tail latency behavior.
                "context_tokens_avg": round(statistics.mean(context_tokens), 1),#Calculates average context size. | Metrics dictionary | Reports average source tokens, rounded to one decimal.
                "expected_term_hit_rate": round(hits / args.runs, 3),#Calculates retrieval hit proportion. | Metrics dictionary | Reports hits divided by runs, rounded to three decimals.
            }
    except (HTTPError, URLError) as error:#Catches API and network failures. | `main` | Produces a concise benchmark failure instead of a traceback.
        raise SystemExit(f"Benchmark request failed: {error}") from error# Exits with a readable error and original exception. | `main` | Stops the benchmark and preserves error context.
    print(json.dumps({"runs_per_workload": args.runs, "workloads": results}, indent=2))#Prints the JSON report. | Standard output | Includes run count and all workload metrics, formatted for readability.

if __name__ == "__main__":#Checks whether the file is executed directly. | Module entry guard | Prevents `main()` from running when imported as a module.
    main()#Starts the benchmark. | Script entry point | Executes the complete benchmark workflow.
