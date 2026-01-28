"""Provider selection logic."""

import random
from typing import List, Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.adapters.registry import AdapterRegistry
from src.models.provider import Provider, ProviderStatus
from src.utils.logger import get_logger

logger = get_logger(__name__)


class ProviderSelector:
    """Select provider based on strategy."""

    def __init__(self, db: AsyncSession, registry: AdapterRegistry):
        """Initialize provider selector."""
        self.db = db
        self.registry = registry

    async def select_provider(
        self,
        strategy: str = "auto",
        provider_preference: Optional[str] = None,
        budget_limit: Optional[float] = None,
        model: Optional[str] = None,
    ) -> Provider:
        """Select a provider based on strategy."""
        # Get available providers
        providers = await self._get_available_providers()

        if not providers:
            raise ValueError("No available providers")

        # If specific provider requested
        if provider_preference and provider_preference != "auto":
            for provider in providers:
                if provider.name == provider_preference or provider.type == provider_preference:
                    return provider
            logger.warning(f"Requested provider {provider_preference} not available, using fallback")

        # Apply selection strategy
        if strategy == "cost_optimized" or provider_preference == "cost_optimized":
            return self._select_by_cost(providers, budget_limit)
        elif strategy == "round_robin":
            return self._select_round_robin(providers)
        elif strategy == "priority":
            return self._select_by_priority(providers)
        else:  # auto
            return self._select_auto(providers)

    async def _get_available_providers(self) -> List[Provider]:
        """Get list of available providers."""
        result = await self.db.execute(
            select(Provider).where(
                Provider.enabled == True,
                Provider.status.in_([ProviderStatus.HEALTHY.value, ProviderStatus.DEGRADED.value]),
            )
        )
        return list(result.scalars().all())

    def _select_by_cost(self, providers: List[Provider], budget_limit: Optional[float]) -> Provider:
        """Select provider with lowest cost."""
        # Sort by cost (input + output average)
        sorted_providers = sorted(
            providers,
            key=lambda p: (p.cost_per_1k_tokens_input + p.cost_per_1k_tokens_output) / 2,
        )

        # Filter by budget if specified
        if budget_limit:
            for provider in sorted_providers:
                avg_cost_per_1k = (provider.cost_per_1k_tokens_input + provider.cost_per_1k_tokens_output) / 2
                if avg_cost_per_1k * 10 <= budget_limit:  # Rough estimate for 10K tokens
                    return provider

        return sorted_providers[0] if sorted_providers else providers[0]

    def _select_round_robin(self, providers: List[Provider]) -> Provider:
        """Select provider using round-robin."""
        return random.choice(providers)

    def _select_by_priority(self, providers: List[Provider]) -> Provider:
        """Select provider by priority."""
        sorted_providers = sorted(providers, key=lambda p: p.priority, reverse=True)
        return sorted_providers[0] if sorted_providers else providers[0]

    def _select_auto(self, providers: List[Provider]) -> Provider:
        """Auto-select provider (priority + health)."""
        # Filter healthy providers first
        healthy = [p for p in providers if p.status == ProviderStatus.HEALTHY.value]
        if healthy:
            return self._select_by_priority(healthy)
        return self._select_by_priority(providers)
