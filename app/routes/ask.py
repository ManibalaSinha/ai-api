#This FastAPI route exposes a /ask POST endpoint that accepts a user query, sends it to an AI agent, logs the request and response, and returns the answer with response latency.
from fastapi import APIRouter#Imports FastAPI's APIRouter class.Where: In the module's dependency-import section.Why: Allows this file to define and export a route group that can be registered by the application.
from app.models.schemas import QueryRequest, QueryResponse#Imports the QueryRequest and QueryResponse Pydantic models.Where: In the module's application-model import section.Why: QueryRequest validates and structures incoming request data, while QueryResponse structures the returned JSON.
from app.services.agent_service import agent#Imports the application's agent callable.Where: In the module's service import section.Why: Provides the AI processing logic used to generate an answer from the user's query.
from app.utils.logger import log_request, log_response#Imports request and response logging functions.Where: In the module's utility import section.Why: Records or enriches logging data for monitoring and latency measurement.


router = APIRouter()#Creates a new FastAPI router instance.Where: At module level, after the imports.Why: Provides the object used to register the /ask endpoint.

@router.post("/ask", response_model=QueryResponse)#Defines a decorator for a POST route.Where: Directly above the ask_question function.Why: Registers ask_question at /ask, tells FastAPI to use POST, and specifies QueryResponse as the response schema.
async def ask_question(request: QueryRequest):#Declares the asynchronous endpoint handler.Where: Below the route decorator.Why: Receives a validated QueryRequest and supports asynchronous FastAPI request handling.
    log_data = log_request(request.query)#Logs the incoming query.Where: As the first operation inside ask_question.Why: Starts request logging and captures logging metadata, including latency information.

    result = agent(request.query)#Sends request.query to the agent service.Where: Immediately after request logging.Why: Generates the AI or application response for the submitted question.

    log_data = log_response(log_data, result)#Logs the generated response and updates log_data.Where: After the agent finishes processing.Why: Records response details and calculates or stores the request's latency.

    return QueryResponse(#Creates and returns the API response model.Where: As the final operation in ask_question.Why: Ensures the endpoint returns data in the required, validated QueryResponse format.
        answer=result,#Assigns the agent's output to the response's answer field.Where: Inside the QueryResponse constructor.Why: Sends the generated answer back to the API caller.
        latency=log_data["latency"]#Reads latency from the updated logging data.Where: Inside the QueryResponse constructor.Why: Returns the measured processing latency alongside the answer.

    )
