import argparse
import json
import math
import statistics
import time
import uuid
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

import tiktoken

ENCODING = tiktoken.encoding_for_model("gpt-4o-mini")
CORPUS = [
    (
        "Python is a high-level programming language used for automation, "
        "data analysis, and application development."
    ),
    (
        "FastAPI is a Python web framework for building HTTP APIs with "
        "request validation and asynchronous endpoint support."
    ),
    (
        "Retrieval-augmented generation (RAG) retrieves relevant document "
        "chunks and provides them as context to a language model."
    ),
]
WORKLOADS = [
    ("language", "What is Python used for?", "Python"),
    ("framework", "Which framework builds Python HTTP APIs?", "FastAPI"),
    ("rag", "How does retrieval-augmented generation ground answers?", "RAG"),
]


def request_json(url, method="GET", data=None, headers=None):
    request = Request(url, data=data, headers=headers or {}, method=method)
    with urlopen(request, timeout=120) as response:
        return json.loads(response.read())


def upload_text(base_url, filename, text):
    boundary = f"rag-benchmark-{uuid.uuid4().hex}"
    body = (
        f"--{boundary}\r\n"
        f'Content-Disposition: form-data; name="file"; filename="{filename}"\r\n'
        "Content-Type: text/plain\r\n\r\n"
    ).encode() + text.encode() + f"\r\n--{boundary}--\r\n".encode()
    request_json(
        f"{base_url}/upload/",
        method="POST",
        data=body,
        headers={"Content-Type": f"multipart/form-data; boundary={boundary}"},
    )


def percentile(values, percentile_value):
    ordered = sorted(values)
    return ordered[max(0, math.ceil(percentile_value * len(ordered)) - 1)]


def main():
    parser = argparse.ArgumentParser(description="Benchmark the running RAG API.")
    parser.add_argument("--base-url", default="http://127.0.0.1:7860")
    parser.add_argument("--runs", type=int, default=3)
    args = parser.parse_args()
    if args.runs < 1:
        parser.error("--runs must be at least 1")

    base_url = args.base_url.rstrip("/")
    try:
        for index, text in enumerate(CORPUS):
            upload_text(base_url, f"benchmark-{index}.txt", text)

        # Warm the model and vector store; report steady-state request metrics.
        request_json(
            f"{base_url}/search?{urlencode({'query': WORKLOADS[0][1]})}"
        )

        results = {}
        for name, query, expected_term in WORKLOADS:
            latencies = []
            context_tokens = []
            hits = 0
            for _ in range(args.runs):
                started = time.perf_counter()
                response = request_json(
                    f"{base_url}/search/?{urlencode({'query': query})}"
                )
                latencies.append((time.perf_counter() - started) * 1000)
                sources = response.get("sources") or []
                source_text = "\n".join(sources)
                context_tokens.append(len(ENCODING.encode(source_text)))
                hits += expected_term.lower() in source_text.lower()

            results[name] = {
                "latency_ms_p50": round(statistics.median(latencies), 2),
                "latency_ms_p95": round(percentile(latencies, 0.95), 2),
                "context_tokens_avg": round(statistics.mean(context_tokens), 1),
                "expected_term_hit_rate": round(hits / args.runs, 3),
            }
    except (HTTPError, URLError) as error:
        raise SystemExit(f"Benchmark request failed: {error}") from error

    print(json.dumps({"runs_per_workload": args.runs, "workloads": results}, indent=2))


if __name__ == "__main__":
    main()
