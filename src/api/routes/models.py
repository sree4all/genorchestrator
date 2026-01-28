"""Model management endpoints."""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.adapters.registry import AdapterRegistry
from src.db.session import get_db
from src.models.provider import Provider, ProviderType
from src.utils.logger import get_logger

logger = get_logger(__name__)

router = APIRouter(prefix="/v1/models", tags=["models"])

# Common models per provider (fallback if API call fails)
COMMON_MODELS = {
    ProviderType.OPENAI.value: [
        "gpt-4-turbo-preview",
        "gpt-4",
        "gpt-3.5-turbo",
        "gpt-3.5-turbo-16k",
        "text-embedding-ada-002",
    ],
    ProviderType.ANTHROPIC.value: [
        "claude-3-opus",
        "claude-3-sonnet-20240229",
        "claude-3-haiku-20240307",
        "claude-2.1",
        "claude-2.0",
    ],
    ProviderType.GOOGLE.value: [
        "gemini-pro",
        "gemini-pro-vision",
        "embedding-001",
    ],
}


@router.get("")
async def list_models(db: AsyncSession = Depends(get_db)) -> dict:
    """List all available models."""
    try:
        result = await db.execute(select(Provider).where(Provider.enabled == True))
        providers = result.scalars().all()

        registry = AdapterRegistry(db)
        await registry.initialize()

        models = []
        for provider in providers:
            try:
                adapter = registry.get_adapter(provider.name)

                # Try to fetch models from provider API
                provider_models = []
                try:
                    if provider.type == ProviderType.OPENAI.value:
                        # OpenAI models endpoint
                        import httpx
                        async with httpx.AsyncClient() as client:
                            response = await client.get(
                                f"{adapter.base_url}/models",
                                headers={"Authorization": f"Bearer {adapter.api_key}"},
                                timeout=5.0,
                            )
                            if response.status_code == 200:
                                data = response.json()
                                provider_models = [
                                    {
                                        "id": model["id"],
                                        "object": "model",
                                        "created": model.get("created", 0),
                                        "owned_by": model.get("owned_by", provider.type),
                                    }
                                    for model in data.get("data", [])
                                ]
                    # For other providers, use common models list
                    if not provider_models:
                        provider_models = [
                            {
                                "id": model_id,
                                "object": "model",
                                "created": int(provider.created_at.timestamp()) if provider.created_at else 0,
                                "owned_by": provider.type,
                            }
                            for model_id in COMMON_MODELS.get(provider.type, [])
                        ]
                except Exception as e:
                    logger.warning(f"Failed to fetch models from {provider.name}: {str(e)}, using defaults")
                    # Use fallback models
                    provider_models = [
                        {
                            "id": model_id,
                            "object": "model",
                            "created": int(provider.created_at.timestamp()) if provider.created_at else 0,
                            "owned_by": provider.type,
                        }
                        for model_id in COMMON_MODELS.get(provider.type, [])
                    ]

                # Add provider metadata to each model
                for model in provider_models:
                    model["provider"] = provider.name
                    model["provider_status"] = provider.status

                models.extend(provider_models)

            except Exception as e:
                logger.warning(f"Error getting models for provider {provider.name}: {str(e)}")
                # Add a basic entry even if we can't fetch models
                models.append(
                    {
                        "id": f"{provider.type}:{provider.name}",
                        "object": "model",
                        "created": int(provider.created_at.timestamp()) if provider.created_at else 0,
                        "owned_by": provider.type,
                        "provider": provider.name,
                        "provider_status": provider.status,
                    }
                )

        return {
            "object": "list",
            "data": models,
        }

    except Exception as e:
        logger.error(f"Error listing models: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Internal server error: {str(e)}",
        )
