#verifies the core RAG pipeline, context-window limits, empty-result behavior, and vector-store metadata handling.
from types import SimpleNamespace#Imports a simple object class used to create fake documents. | This test file | Provides `.page_content` objects without defining a real document class.
from unittest.mock import Mock, patch#mports test doubles and temporary dependency replacement. | This test file | Allows testing without real databases or language models.

from app.services import rag_service, vector_store#Imports the RAG and vector-store modules under test. | `app/services/` | Gives the tests access to the functions and constants they verify.


def test_context_respects_token_budget_and_preserves_rank_order():#Defines the context-budget test. | `tests/test_rag.py` | Verifies retrieval context is short and highest-ranked text comes first.
    docs = [#Starts a list of fake documents. | Inside the first test | Replaces real search results with predictable test data.
        SimpleNamespace(page_content="top-ranked " * 20),#Creates a document whose content repeats `"top-ranked "` 20 times. | First item in `docs` | Represents the highest-ranked result and creates enough text to test truncation
        SimpleNamespace(page_content="second-ranked " * 20),#Creates a document whose content repeats `"second-ranked "` 20 times. | Second item in `docs` | Represents the lower-ranked result.
    ]

    context = rag_service._build_context(docs, max_tokens=10)#Builds context from `docs` with a 10-token limit. | `rag_service._build_context()` | Tests whether the private context-building helper obeys the supplied budget.

    assert len(rag_service.TOKEN_ENCODING.encode(context)) <= 10#Encodes the context and asserts it contains at most 10 tokens. | This test | Verifies the limit using the real tokenizer rather than text length.
    assert context.startswith("top-ranked")#Asserts the context begins with the first document’s content. | This test | Verifies ranking order is preserved during context construction.

def test_rag_pipeline_uses_bounded_retrieved_context():#Defines the bounded RAG-pipeline test. | `tests/test_rag.py` | Verifies retrieval, source context, and answer generation work together.
    docs = [SimpleNamespace(page_content="Python knowledge " * 1000)]#Creates a fake document containing 1,000 repeated phrases. | Inside the second test | Simulates an oversized retrieval result that must be bounded.
    llm = Mock()#Creates a mock language-model object. | Inside the second test | Avoids calling a real LLM.
    llm.invoke.return_value.content = "Python answer"#Configures the mock model’s return value. | `llm.invoke()` | Makes the answer deterministic: `"Python answer"`.
    with (#Starts a context manager block that patches dependencies. | Inside the second test | Automatically restores all patched objects after the block.
        patch.object(vector_store, "search_vector", return_value=docs) as search,#Replaces `search_vector` with a mock returning `docs`. | `vector_store.search_vector` | Removes the real vector database while capturing the search call as `search`.
        patch.object(rag_service, "get_llm", return_value=llm),#Replaces `get_llm` with a function that returns `llm`. | `rag_service.get_llm` | Prevents creation or invocation of a real language model.
    ):
        answer, sources = rag_service.query_documents("What is Python?")# Runs the RAG query using the mocked services. | `rag_service.query_documents()` | Exercises retrieval, context construction, and answer generation.
    assert answer == "Python answer"#Asserts the pipeline returns the mock LLM answer. | This test | Confirms the response is propagated correctly.
    search.assert_called_once_with("What is Python?", top_k=rag_service.TOP_K)#Checks that search received exactly the query and configured `TOP_K`. | Mock `search_vector` call | Prevents incorrect retrieval parameters or duplicate searches.
    assert len(rag_service.TOKEN_ENCODING.encode(sources[0])) <= rag_service.MAX_CONTEXT_TOKENS#Checks the first source does not exceed the configured context-token limit. | `sources[0]` | Ensures the RAG pipeline preserves a bounded context.

def test_empty_retrieval_skips_llm():#Defines the empty-retrieval test. | `tests/test_rag.py` | Verifies that an unknown query does not unnecessarily invoke the LLM.
    with (#Starts dependency patches. | Inside the third test | Keeps the test isolated from external services
        patch.object(vector_store, "search_vector", return_value=[]),#Makes vector search return an empty list. | `vector_store.search_vector` | Simulates no documents matching the query.
        patch.object(rag_service, "get_llm") as get_llm,#Replaces `get_llm` with a mock and captures it as `get_llm`. | `rag_service.get_llm` | Detects whether the pipeline incorrectly initializes the LLM.
    ):
        assert rag_service.query_documents("unknown") == ("I don't know.", [])#Queries the service and asserts the fallback response. | This test | Verifies it returns a safe answer and no sources when retrieval is empty.

    get_llm.assert_not_called()#Asserts `get_llm` was never invoked. | Mock `get_llm` call | Prevents expensive, unnecessary model initialization.


def test_add_chunks_persists_source_metadata():#Defines the source-metadata persistence test. | `tests/test_rag.py` | Verifies indexed chunks retain their provenance.
    store = Mock()#Creates a mock vector-store object. | Inside the fourth test | Avoids real indexing operations.
    store.add_texts.return_value = ["chunk-id"]#Configures the mock to return a stored chunk ID. | `store.add_texts()` | Provides a deterministic result for the test.
    with patch.object(vector_store, "_get_vectorstore", return_value=store):#Replaces `_get_vectorstore` with a function returning `store`. | `vector_store._get_vectorstore` | Keeps chunk insertion in memory.
        ids = vector_store.add_chunks(["useful text"], source="guide.txt")#Adds one chunk with a source filename. | vector_store.add_chunks()` | Exercises chunk creation and metadata attachment

    assert ids == ["chunk-id"]#Asserts the function returns the vector store’s chunk IDs. | This test | Confirms IDs are propagated rather than discarded.
    store.add_texts.assert_called_once()#Asserts text insertion happened exactly once. | Mock `store.add_texts` | Prevents missing, duplicated, or repeated indexing.
    args, kwargs = store.add_texts.call_args#
Retrieves positional and keyword arguments from the mock call. | Mock call metadata | Allows detailed verification of the data passed to the store.
    assert args[0] == ["useful text"]#Asserts the first positional argument contains the chunk text. | `args[0]` | Confirms the original text is indexed unchanged.
    assert kwargs["metadatas"] == [{"source": "guide.txt"}]#Asserts the source filename is stored as metadata. | `kwargs["metadatas"]` | Preserves information about which file supplied the chunk.


def test_empty_chunks_do_not_create_vector_store():#Defines the empty-chunk test. | `tests/test_rag.py` | Verifies blank inputs fail safely without allocating a vector store.
    with patch.object(vector_store, "_get_vectorstore") as get_vectorstore:#Replaces `_get_vectorstore` with a mock and captures it. | `vector_store._get_vectorstore` | Tests whether the store is created unnecessarily.
        assert vector_store.add_chunks(["", "  "]) == []#Adds empty and whitespace-only chunks and asserts an empty result. | `vector_store.add_chunks()` | Confirms blank content is filtered before indexing.

    get_vectorstore.assert_not_called()#Asserts `_get_vectorstore` was never invoked. | Mock `get_vectorstore` call | Confirms blank input returns early without creating a database.