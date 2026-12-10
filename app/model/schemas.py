#defines the request and response data shapes for API operations using Pydantic. It validates incoming query data and standardizes outgoing query results.
from pydantic import BaseModel#Imports Pydantic's BaseModel class.Where:on 1st line of schemas file. Uses Pydantic, a data-validation library for Python.Why: BaseModel provides validation, serialization, and parsing for API request and response classes.
from typing import Optional#Imports the Optional type.Where: after importing Basemodel on 2nd line. Uses Python's standard typing module.Why: Allows fields to accept either a specified type or None.

class QueryRequest(BaseModel):#Defines the QueryRequest Pydantic model.Where:after import module. Used for validating request data sent to an API endpoint.Why: Provides a consistent structure for query requests and lets Pydantic reject invalid input.
    query: str#Declares a required query field of type str.Where:in class QueryRequest. Stored as part of the incoming QueryRequest payload.Why: The API needs the user's text query to generate an answer.
    user_id: Optional[str] = None#Declares an optional user_id field of type str.Where: after query str in class QueryRequest. Stored as part of the incoming QueryRequest payload.Why: Associates a request with a user when available; defaults to None when omitted.

class QueryResponse(BaseModel):#Defines the QueryResponse Pydantic model.Where: after class QueryRequest.Used for structuring API response data.Why: Ensures every query response follows a predictable and validated format.
    answer: str#Declares a required answer field of type str.Where:in class QueryResponse. Returned in the API response.Why: Contains the generated answer to the user's query.
    source: Optional[str] = None#Declares an optional source field of type str.Where:after answer str in class QueryResponse. Returned in the API response.Why: Identifies the answer's source when one is available and is None otherwise.
    latency: float#Declares a required latency field of type float.Where:after source optional in QueryResponse. Returned in the API response.Why: Records query processing or response latency, typically measured in seconds or milliseconds.
