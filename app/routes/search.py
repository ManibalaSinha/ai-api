#defines the API endpoint for searching uploaded documents. It accepts a non-empty search query, passes it to the RAG service (rag.query_documents), and returns the generated answer along with the source documents.
from fastapi import APIRouter, Query#Imports FastAPI routing utilities. APIRouter groups related endpoints, while Query adds request-query validation.Where:on 1st line of search file. Used by this route module to register the search endpoint and validate the query parameter.Why: Provides the FastAPI components needed to expose the RAG search API.
from app.services import rag#Imports the application’s RAG service module.Where:on 2nd line of search file. Used in the / endpoint.Why: Enables the route to retrieve answers and source documents from uploaded files.

router = APIRouter()#Creates a router instance.Where:on 3rd line of search file. Registers the application’s routes in this module.Why: Allows endpoints to be included centrally in the main FastAPI application.

@router.get("/")#Declares a FastAPI GET endpoint at /.Where:on 4th line of search file. Serves the router’s root path.Why: Defines the HTTP method and URL used to submit a search request.
def search(query: str = Query(..., min_length=1)):#Defines the search handler and requires a string query parameter with at least one character.Where:on 5th line of search file. Executes when a client calls this route.Why: Ensures the RAG pipeline receives a valid, non-empty search phrase.


    """
    Search uploaded documents using RAG pipeline#Adds a Python docstring describing the endpoint.Where:on line of search file. Appears inside the search function.Why: Documents that the route searches uploaded documents.
    """
    answer, source_docs = rag.query_documents(query)#Sends the search text to the RAG service and receives an answer plus supporting documents.Where:on  line of search file. Runs inside the search handler.Why: Performs the document retrieval and answer-generation work.
    return {"query": query, "answer": answer, "sources": source_docs}#Builds and returns a JSON-compatible dictionary.Where:on last line of search file. Returned as the HTTP response for successful requests.
#Why: Gives clients the original query, generated answer, and source documents used.
