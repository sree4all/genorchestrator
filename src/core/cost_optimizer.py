"""Cost optimization engine."""

from typing import Dict, Optional

from sqlalchemy.ext.asyncio import AsyncSession

from src.adapters.base import BaseAdapter
from src.models.provider import Provider
from src.utils.logger import get_logger

logger = get_logger(__name__)


class CostOptimizer:
    """Optimize costs across providers."""

    def __init__(self, db: AsyncSession):
        """Initialize cost optimizer."""
        self.db = db

    def calculate_request_cost(
        self,
        adapter: BaseAdapter,
        provider: Provider,
        prompt_tokens: int,
        completion_tokens: int,
        model: str,
    ) -> float:
        """Calculate cost for a request."""
        try:
            return adapter.calculate_cost(prompt_tokens, completion_tokens, model)
        except Exception as e:
            logger.warning(f"Error calculating cost: {str(e)}, using provider defaults")
            # Fallback to provider's default pricing
            input_cost = (prompt_tokens / 1000) * provider.cost_per_1k_tokens_input
            output_cost = (completion_tokens / 1000) * provider.cost_per_1k_tokens_output
            return input_cost + output_cost

    def check_budget_limit(
        self,
        cost: float,
        budget_limit: Optional[float],
    ) -> bool:
        """Check if cost is within budget limit."""
        if budget_limit is None:
            return True
        return cost <= budget_limit

    def optimize_provider_selection(
        self,
        providers: list[Provider],
        estimated_tokens: int,
        budget_limit: Optional[float] = None,
    ) -> Optional[Provider]:
        """Select best provider based on cost."""
        if not providers:
            return None

        # Calculate estimated cost for each provider
        provider_costs = []
        for provider in providers:
            # Rough estimate: assume 50/50 input/output split
            input_tokens = estimated_tokens // 2
            output_tokens = estimated_tokens // 2

            estimated_cost = (
                (input_tokens / 1000) * provider.cost_per_1k_tokens_input
                + (output_tokens / 1000) * provider.cost_per_1k_tokens_output
            )

            # Filter by budget
            if budget_limit and estimated_cost > budget_limit:
                continue

            provider_costs.append((provider, estimated_cost))

        if not provider_costs:
            return None

        # Select cheapest
        provider_costs.sort(key=lambda x: x[1])
        return provider_costs[0][0]
