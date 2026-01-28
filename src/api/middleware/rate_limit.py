"""Rate limiting middleware."""

from typing import Callable, Optional

from fastapi import Request, Response, status
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import JSONResponse

from src.services.cache import CacheService
from src.utils.config import settings
from src.utils.exceptions import RateLimitError
from src.utils.logger import get_logger

logger = get_logger(__name__)

# Global cache service instance (will be initialized in app startup)
_cache_service: Optional[CacheService] = None


def set_cache_service(cache_service: CacheService) -> None:
    """Set the global cache service instance."""
    global _cache_service
    _cache_service = cache_service


class RateLimitMiddleware(BaseHTTPMiddleware):
    """Rate limiting middleware."""

    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        """Check rate limits before processing request."""
        if not settings.RATE_LIMIT_ENABLED:
            return await call_next(request)

        # Get API key from request
        api_key = None
        authorization = request.headers.get("Authorization")
        if authorization:
            if authorization.startswith("Bearer "):
                api_key = authorization.replace("Bearer ", "").strip()
            elif authorization.startswith("ApiKey "):
                api_key = authorization.replace("ApiKey ", "").strip()

        # If no API key, skip rate limiting (will fail auth later)
        if not api_key or not _cache_service:
            return await call_next(request)

        # Check rate limit using Redis
        try:
            import hashlib
            api_key_hash = hashlib.sha256(api_key.encode()).hexdigest()
            rate_limit_key = f"rate_limit:{api_key_hash}"

            if not _cache_service or not _cache_service.redis_client:
                # Redis not available, skip rate limiting
                return await call_next(request)

            # Get current count from Redis
            current_count_str = await _cache_service.redis_client.get(rate_limit_key)
            current_count = int(current_count_str) if current_count_str else 0

            # Check if limit exceeded
            if current_count >= settings.RATE_LIMIT_REQUESTS:
                logger.warning(f"Rate limit exceeded for API key: {api_key_hash[:8]}...")
                raise HTTPException(
                    status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                    detail=f"Rate limit exceeded. Maximum {settings.RATE_LIMIT_REQUESTS} requests per {settings.RATE_LIMIT_WINDOW} seconds.",
                )

            # Increment counter using pipeline for atomicity
            pipe = _cache_service.redis_client.pipeline()
            pipe.incr(rate_limit_key)
            pipe.expire(rate_limit_key, settings.RATE_LIMIT_WINDOW)
            await pipe.execute()

            response = await call_next(request)
            return response

        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Error in rate limiting: {str(e)}")
            # On error, allow request to proceed (fail open)
            return await call_next(request)
