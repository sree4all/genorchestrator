"""Failover management."""

import asyncio
from typing import Any, List, Optional, Tuple

from sqlalchemy.ext.asyncio import AsyncSession

from src.adapters.base import BaseAdapter
from src.adapters.registry import AdapterRegistry
from src.core.provider_selector import ProviderSelector
from src.models.provider import Provider, ProviderStatus
from src.utils.exceptions import ProviderError, ProviderUnavailableError
from src.utils.logger import get_logger

logger = get_logger(__name__)


class FailoverManager:
    """Manage failover between providers."""

    def __init__(self, db: AsyncSession, registry: AdapterRegistry, selector: ProviderSelector):
        """Initialize failover manager."""
        self.db = db
        self.registry = registry
        self.selector = selector
        self.max_retries = 3
        self.retry_delays = [0.5, 1.0, 2.0]  # seconds

    async def execute_with_failover(
        self,
        operation: callable,
        provider: Provider,
        fallback_enabled: bool = True,
        **kwargs,
    ) -> Tuple[Any, Provider]:
        """Execute operation with automatic failover."""
        last_error = None
        tried_providers = [provider]

        for attempt in range(self.max_retries):
            try:
                adapter = self.registry.get_adapter(provider.name)
                result = await operation(adapter, **kwargs)
                return result, provider

            except (ProviderError, ProviderUnavailableError) as e:
                last_error = e
                logger.warning(f"Provider {provider.name} failed: {str(e)}")

                if not fallback_enabled or attempt >= self.max_retries - 1:
                    break

                # Wait before retry
                await asyncio.sleep(self.retry_delays[attempt])

                # Select fallback provider
                try:
                    provider = await self._select_fallback(tried_providers)
                    tried_providers.append(provider)
                    logger.info(f"Failing over to provider: {provider.name}")
                except ValueError:
                    logger.error("No fallback providers available")
                    break

        # All retries failed
        raise ProviderUnavailableError(
            f"All providers failed. Last error: {str(last_error)}"
        ) from last_error

    async def _select_fallback(self, tried_providers: List[Provider]) -> Provider:
        """Select a fallback provider."""
        # Get all available providers except tried ones
        tried_names = {p.name for p in tried_providers}
        available = await self.selector._get_available_providers()
        fallback_options = [p for p in available if p.name not in tried_names]

        if not fallback_options:
            raise ValueError("No fallback providers available")

        # Select by priority
        return self.selector._select_by_priority(fallback_options)

    async def update_provider_health(self, provider: Provider, is_healthy: bool) -> None:
        """Update provider health status."""
        if is_healthy:
            provider.status = ProviderStatus.HEALTHY.value
        else:
            provider.status = ProviderStatus.UNHEALTHY.value

        await self.db.commit()
