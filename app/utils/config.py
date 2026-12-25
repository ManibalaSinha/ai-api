import os
from functools import lru_cache

from langchain_openai import ChatOpenAI, OpenAIEmbeddings

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
LANGCHAIN_TRACING_V2 = os.getenv("LANGCHAIN_TRACING_V2", "false")
LANGCHAIN_PROJECT = os.getenv("LANGCHAIN_PROJECT", "default")
MODEL_NAME = "gpt-4o-mini"


@lru_cache(maxsize=1)
def get_llm():
    return ChatOpenAI(
        api_key=OPENAI_API_KEY,
        model=MODEL_NAME,
        temperature=0,
        max_tokens=512,
    )


@lru_cache(maxsize=1)
def get_embeddings():
    return OpenAIEmbeddings(api_key=OPENAI_API_KEY)
