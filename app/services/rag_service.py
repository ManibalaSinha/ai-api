import tiktoken
from langsmith import traceable

from app.services import vector_store
from app.utils.config import get_llm

MAX_CONTEXT_TOKENS = 1200
TOP_K = 3
TOKEN_ENCODING = tiktoken.encoding_for_model("gpt-4o-mini")


def _build_context(retrieved_docs, max_tokens=MAX_CONTEXT_TOKENS):
    context = "\n".join(doc.page_content for doc in retrieved_docs)
    return TOKEN_ENCODING.decode(TOKEN_ENCODING.encode(context)[:max_tokens])


@traceable(name="RAG Pipeline", metadata={"type": "retrieval"})
def query_documents(query: str) -> tuple[str, list[str]]:
    retrieved_docs = vector_store.search_vector(query, top_k=TOP_K)
    context = _build_context(retrieved_docs)
    if not context:
        return "I don't know.", []

    prompt = f"""Answer only from the context. If it does not contain the answer, say "I don't know."

Context:
{context}

Question:
{query}
"""
    response = get_llm().invoke(prompt)
    return response.content, [context]


def rag_pipeline(query: str) -> str:
    return query_documents(query)[0]
