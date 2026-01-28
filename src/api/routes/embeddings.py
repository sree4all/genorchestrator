"""Embeddings endpoint."""

import time

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.api.middleware.auth import get_api_key
from src.api.schemas.requests import EmbeddingRequest
from src.api.schemas.responses import EmbeddingResponse
from src.core.orchestrator import Orchestrator
from src.db.session import get_db
from src.utils.logger import get_logger

logger = get_logger(__name__)

router = APIRouter(prefix="/v1/embeddings", tags=["embeddings"])


@router.post("", response_model=EmbeddingResponse)
async def create_embedding(
    request: EmbeddingRequest,
    db: AsyncSession = Depends(get_db),
    api_key: str = Depends(get_api_key),
) -> EmbeddingResponse:
    """Create embeddings."""
    start_time = time.time()

    try:
        orchestrator = Orchestrator(db)
        await orchestrator.initialize()

        result = await orchestrator.route_embedding(
            input_text=request.input,
            model=request.model,
            provider_preference=request.provider_preference,
            budget_limit=request.budget_limit,
            fallback_enabled=request.fallback_enabled,
        )

        latency_ms = (time.time() - start_time) * 1000

        response = EmbeddingResponse(
            object="list",
            data=result.get("data", []),
            model=result.get("model", request.model or "unknown"),
            usage=result.get("usage", {"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0}),
            provider=result.get("provider"),
            cost=result.get("cost"),
            latency_ms=latency_ms,
        )

        return response

    except Exception as e:
        logger.error(f"Error creating embedding: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Internal server error: {str(e)}",
        )
