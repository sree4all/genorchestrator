"""Adapter registry for managing providers."""

from typing import Dict, Optional

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from src.adapters.anthropic_adapter import AnthropicAdapter
from src.adapters.base import BaseAdapter
from src.adapters.google_adapter import GoogleAdapter
from src.adapters.openai_adapter import OpenAIAdapter
from src.models.provider import Provider, ProviderType
from src.utils.config import settings
from src.utils.exceptions import ProviderNotFoundError
from src.utils.logger import get_logger

logger = get_logger(__name__)


class AdapterRegistry:
    """Registry for managing provider adapters."""

    def __init__(self, db: AsyncSession):
        """Initialize registry."""
        self.db = db
        self._adapters: Dict[str, BaseAdapter] = {}
        self._providers: Dict[str, Provider] = {}

    async def initialize(self) -> None:
        """Initialize adapters from database."""
        result = await self.db.execute(select(Provider).where(Provider.enabled == True))
        providers = result.scalars().all()

        for provider in providers:
            await self.register_provider(provider)

    async def register_provider(self, provider: Provider) -> BaseAdapter:
        """Register a provider adapter."""
        # Get API key (decrypt if needed)
        api_key = await self._get_api_key(provider)

        # Create adapter based on provider type
        adapter = self._create_adapter(provider.type, api_key, provider.base_url, provider.config)

        self._adapters[provider.name] = adapter
        self._providers[provider.name] = provider

        logger.info(f"Registered provider: {provider.name} ({provider.type})")
        return adapter

    def _create_adapter(
        self, provider_type: str, api_key: str, base_url: Optional[str], config: Optional[Dict]
    ) -> BaseAdapter:
        """Create adapter instance."""
        if provider_type == ProviderType.OPENAI.value:
            return OpenAIAdapter(api_key, base_url, config)
        elif provider_type == ProviderType.ANTHROPIC.value:
            return AnthropicAdapter(api_key, base_url, config)
        elif provider_type == ProviderType.GOOGLE.value:
            return GoogleAdapter(api_key, base_url, config)
        else:
            raise ValueError(f"Unknown provider type: {provider_type}")

    async def _get_api_key(self, provider: Provider) -> str:
        """Get API key for provider."""
        # If encrypted, decrypt it
        if provider.api_key_encrypted:
            from src.utils.encryption import decrypt_api_key
            return decrypt_api_key(provider.api_key_encrypted)

        # Otherwise, get from settings
        provider_type = provider.type
        if provider_type == ProviderType.OPENAI.value:
            return settings.OPENAI_API_KEY
        elif provider_type == ProviderType.ANTHROPIC.value:
            return settings.ANTHROPIC_API_KEY
        elif provider_type == ProviderType.GOOGLE.value:
            return settings.GOOGLE_API_KEY
        else:
            raise ValueError(f"Unknown provider type: {provider_type}")

    def get_adapter(self, provider_name: str) -> BaseAdapter:
        """Get adapter for provider."""
        adapter = self._adapters.get(provider_name)
        if not adapter:
            raise ProviderNotFoundError(f"Provider not found: {provider_name}")
        return adapter

    def get_provider(self, provider_name: str) -> Provider:
        """Get provider model."""
        provider = self._providers.get(provider_name)
        if not provider:
            raise ProviderNotFoundError(f"Provider not found: {provider_name}")
        return provider

    def list_providers(self) -> list[str]:
        """List all registered provider names."""
        return list(self._adapters.keys())

    async def health_check_all(self) -> Dict[str, bool]:
        """Check health of all providers."""
        results = {}
        for name, adapter in self._adapters.items():
            try:
                results[name] = await adapter.health_check()
            except Exception as e:
                logger.error(f"Health check failed for {name}: {str(e)}")
                results[name] = False
        return results
