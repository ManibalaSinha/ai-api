from types import SimpleNamespace
from unittest.mock import Mock, patch

from app.services import rag_service, vector_store


def test_context_respects_token_budget_and_preserves_rank_order():
    docs = [
        SimpleNamespace(page_content="top-ranked " * 20),
        SimpleNamespace(page_content="second-ranked " * 20),
    ]

    context = rag_service._build_context(docs, max_tokens=10)

    assert len(rag_service.TOKEN_ENCODING.encode(context)) <= 10
    assert context.startswith("top-ranked")


def test_rag_pipeline_uses_bounded_retrieved_context():
    docs = [SimpleNamespace(page_content="Python knowledge " * 1000)]
    llm = Mock()
    llm.invoke.return_value.content = "Python answer"
    with (
        patch.object(vector_store, "search_vector", return_value=docs) as search,
        patch.object(rag_service, "get_llm", return_value=llm),
    ):
        answer, sources = rag_service.query_documents("What is Python?")

    assert answer == "Python answer"
    search.assert_called_once_with("What is Python?", top_k=rag_service.TOP_K)
    assert len(rag_service.TOKEN_ENCODING.encode(sources[0])) <= rag_service.MAX_CONTEXT_TOKENS


def test_empty_retrieval_skips_llm():
    with (
        patch.object(vector_store, "search_vector", return_value=[]),
        patch.object(rag_service, "get_llm") as get_llm,
    ):
        assert rag_service.query_documents("unknown") == ("I don't know.", [])

    get_llm.assert_not_called()


def test_add_chunks_persists_source_metadata():
    store = Mock()
    store.add_texts.return_value = ["chunk-id"]
    with patch.object(vector_store, "_get_vectorstore", return_value=store):
        ids = vector_store.add_chunks(["useful text"], source="guide.txt")

    assert ids == ["chunk-id"]
    store.add_texts.assert_called_once()
    args, kwargs = store.add_texts.call_args
    assert args[0] == ["useful text"]
    assert kwargs["metadatas"] == [{"source": "guide.txt"}]


def test_empty_chunks_do_not_create_vector_store():
    with patch.object(vector_store, "_get_vectorstore") as get_vectorstore:
        assert vector_store.add_chunks(["", "  "]) == []

    get_vectorstore.assert_not_called()
