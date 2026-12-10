#file retrieves relevant document chunks from a vector database and uses an OpenAI chat model to generate an answer grounded in that context.
from app.services import vector_store, embeddings#Imports the vector store, embeddings module.Where:on 1st line of rag file. Module-level imports, loaded once when rag.py is imported.Why: vector_store searches stored document embeddings.
import os#os reads environment variables.Where:on 2nd line of rag file.

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))#Creates an OpenAI client using the OPENAI_API_KEY environment variable.Where:on 3rd line of rag file. Module-level initialization.Why: Configures authentication once so the query function can reuse the client.

def query_documents(query: str) -> tuple[str, list]:#Defines the main retrieval-and-answer function.Where:on 4th line of rag file.Why: Accepts a user question and returns both the generated answer and the retrieved source chunks.
    """
    Retrieve top chunks and generate final answer from LLM#Provides a short docstring describing the function.Where: Inside query_documents.Why: Documents that the function performs retrieval and answer generation.
    """
    top_chunks = vector_store.search_vector(query, top_k=3)#Searches the vector store for the three chunks most relevant to the query.Where: At the beginning of query_documents.Why: Supplies relevant document context to the language model instead of answering from its general knowledge alone
    context_text = "\n".join([chunk for chunk, _ in top_chunks])#Extracts each chunk and joins them into one newline-separated string.Where: Immediately after retrieving search results.Why: Converts the retrieval results into a format suitable for embedding in the LLM prompt.

    prompt = f"""# Declares and initializes the prompt string passed to the language model. Where:on line of rag file.

    You are a helpful assistant. Use the following context to answer the question.

    Context:
    {context_text}#It combines retrieved context with the user's question into a single instruction. Where:on line of rag file.

    Question:
    {query}#Builds an instruction prompt containing the retrieved context and user question. Where:on line of rag file

    Answer:
    """#Constructs the RAG prompt used for answer generation. Where:on line of rag file.Why: It gives the model relevant retrieved context and a clear question, helping.it produce a grounded answer rather than relying only on its existing knowledge.

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": prompt}]
    )#Sends the generated prompt to the gpt-4o-mini chat model.Where: Inside query_documents, after prompt construction.Why: Performs the final natural-language answer generation.
    answer = response.choices[0].message["content"]#Extracts the first generated answer from the API response.Where: Immediately after the API call.Why: Produces the text answer returned to the caller
    return answer, [chunk for chunk, _ in top_chunks]#Returns the generated answer and the three retrieved text chunks.Where: Final line of query_documents.Why: Allows the application to display the answer while retaining the supporting context used to generate it.
