"""Health check endpoint."""

from typing import Optional

from fastapi import APIRouter, Depends
from sqlalchemy import select, text
from sqlalchemy.ext.asyncio import AsyncSession

from src.adapters.registry import AdapterRegistry
from src.api.schemas.responses import HealthResponse
from src.db.session import get_db
from src.models.provider import Provider
from src.services.cache import CacheService
from src.utils.config import settings
from src.utils.logger import get_logger

logger = get_logger(__name__)

router = APIRouter(tags=["health"])

# Global cache service instance (will be set during app initialization)
_cache_service: Optional[CacheService] = None


def set_cache_service(cache_service: CacheService) -> None:
    """Set the global cache service instance."""
    global _cache_service
    _cache_service = cache_service


@router.get("/health", response_model=HealthResponse)
async def health_check(db: AsyncSession = Depends(get_db)) -> HealthResponse:
    """Health check endpoint."""
    # Check database
    db_status = "unknown"
    try:
        await db.execute(text("SELECT 1"))
        db_status = "healthy"
    except Exception as e:
        logger.error(f"Database health check failed: {str(e)}")
        db_status = "unhealthy"

    # Check Redis
    redis_status = "unknown"
    try:
        if _cache_service and _cache_service.redis_client:
            await _cache_service.redis_client.ping()
            redis_status = "healthy"
        else:
            redis_status = "unhealthy"
    except Exception as e:
        logger.error(f"Redis health check failed: {str(e)}")
        redis_status = "unhealthy"

    # Check providers
    providers_status = {}
    try:
        # Get adapter registry and check provider health
        registry = AdapterRegistry(db)
        await registry.initialize()
        health_results = await registry.health_check_all()

        # Convert boolean results to status strings
        for provider_name, is_healthy in health_results.items():
            providers_status[provider_name] = "healthy" if is_healthy else "unhealthy"

        # Also check provider status from database
        result = await db.execute(select(Provider).where(Provider.enabled == True))
        providers = result.scalars().all()
        for provider in providers:
            if provider.name not in providers_status:
                providers_status[provider.name] = provider.status

    except Exception as e:
        logger.error(f"Provider health check failed: {str(e)}")
        # Don't fail overall health check if provider check fails

    overall_status = "healthy" if db_status == "healthy" and redis_status == "healthy" else "degraded"

    return HealthResponse(
        status=overall_status,
        version=settings.APP_VERSION,
        database=db_status,
        redis=redis_status,
        providers=providers_status,
    )
