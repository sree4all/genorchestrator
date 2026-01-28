"""Chat completions endpoint."""

import time
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.api.middleware.auth import get_api_key
from src.api.schemas.requests import ChatCompletionRequest
from src.api.schemas.responses import ChatCompletionResponse
from src.core.orchestrator import Orchestrator
from src.db.session import get_db
from src.utils.logger import get_logger

logger = get_logger(__name__)

router = APIRouter(prefix="/v1/chat", tags=["chat"])


@router.post("/completions", response_model=ChatCompletionResponse)
async def create_chat_completion(
    request: ChatCompletionRequest,
    db: AsyncSession = Depends(get_db),
    api_key: str = Depends(get_api_key),
) -> ChatCompletionResponse:
    """Create a chat completion."""
    start_time = time.time()

    try:
        # Initialize orchestrator for this request
        orchestrator = Orchestrator(db)
        await orchestrator.initialize()

        # Convert Pydantic Message objects to dicts
        messages_dict = [msg.model_dump() if hasattr(msg, 'model_dump') else dict(msg) for msg in request.messages]
        
        # Route request
        result = await orchestrator.route_chat_completion(
            messages=messages_dict,
            model=request.model,
            temperature=request.temperature,
            max_tokens=request.max_tokens,
            provider_preference=request.provider_preference,
            budget_limit=request.budget_limit,
            fallback_enabled=request.fallback_enabled,
        )

        latency_ms = (time.time() - start_time) * 1000

        # Build response
        response = ChatCompletionResponse(
            id=result.get("id", "genorchestrator-" + str(int(time.time()))),
            created=int(time.time()),
            model=result.get("model", request.model or "unknown"),
            choices=result.get("choices", []),
            usage=result.get("usage", {"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0}),
            provider=result.get("provider"),
            cost=result.get("cost"),
            latency_ms=latency_ms,
        )

        return response

    except Exception as e:
        logger.error(f"Error creating chat completion: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Internal server error: {str(e)}",
        )
