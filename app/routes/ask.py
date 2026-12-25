from fastapi import APIRouter

from app.model.schemas import QueryRequest, QueryResponse
from app.services.rag_service import rag_pipeline
from app.utils.logger import log_request, log_response

router = APIRouter()


@router.post("/ask", response_model=QueryResponse)
def ask_question(request: QueryRequest):
    log_data = log_request(request.query)
    answer = rag_pipeline(request.query)
    log_data = log_response(log_data, answer)
    return QueryResponse(answer=answer, latency=log_data["latency"])
