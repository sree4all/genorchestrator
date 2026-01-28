"""FastAPI application entry point."""

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from src.api.middleware.logging import LoggingMiddleware
from src.api.middleware.rate_limit import RateLimitMiddleware, set_cache_service as set_rate_limit_cache
from src.api.routes import chat, completions, embeddings, health, models
from src.api.routes.health import set_cache_service as set_health_cache
from src.db.session import close_db, init_db
from src.services.cache import CacheService
from src.utils.config import settings
from src.utils.logger import setup_logging

# Setup logging
setup_logging()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan events."""
    # Startup
    await init_db()

    # Initialize Redis cache
    cache_service = CacheService()
    await cache_service.connect()

    # Set cache service for middleware and routes
    set_rate_limit_cache(cache_service)
    set_health_cache(cache_service)

    # Store in app state for access elsewhere
    app.state.cache_service = cache_service

    yield

    # Shutdown
    await cache_service.disconnect()
    await close_db()


# Create FastAPI app
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="Multi-vendor GenAI orchestration platform",
    lifespan=lifespan,
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Custom middleware
app.add_middleware(LoggingMiddleware)
app.add_middleware(RateLimitMiddleware)

# Include routers
app.include_router(health.router)
app.include_router(chat.router)
app.include_router(completions.router)
app.include_router(embeddings.router)
app.include_router(models.router)


@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "name": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "docs": "/docs",
        "health": "/health",
    }
