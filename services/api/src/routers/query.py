"""Query router for asking questions."""
from fastapi import APIRouter, Depends

from src.core.auth import verify_token
from src.rag.agent import generate_answer
from src.rag.schema import Answer, QueryPayload

router = APIRouter()


@router.post("", response_model=Answer)
async def query_documents(
    payload: QueryPayload,
    token: str = Depends(verify_token),
) -> Answer:
    """
    Query documents with a question.
    
    Process flow:
    1. Retrieve top-k relevant chunks
    2. Compose prompt with sources
    3. Generate answer with OpenAI
    4. Extract citations
    
    Returns answer with citations and latency.
    """
    answer = generate_answer(payload.question, payload.top_k)
    return answer

