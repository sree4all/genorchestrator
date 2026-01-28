"""Main orchestration engine."""

import time
from typing import Any, Dict, List, Optional, Union

from sqlalchemy.ext.asyncio import AsyncSession

from src.adapters.registry import AdapterRegistry
from src.core.cost_optimizer import CostOptimizer
from src.core.failover import FailoverManager
from src.core.provider_selector import ProviderSelector
from src.models.provider import Provider
from src.models.request import RequestLog
from src.utils.logger import get_logger

logger = get_logger(__name__)


class Orchestrator:
    """Main orchestration engine."""

    def __init__(self, db: AsyncSession):
        """Initialize orchestrator."""
        self.db = db
        self.registry = AdapterRegistry(db)
        self.selector = ProviderSelector(db, self.registry)
        self.failover = FailoverManager(db, self.registry, self.selector)
        self.cost_optimizer = CostOptimizer(db)

    async def initialize(self) -> None:
        """Initialize orchestrator (load providers)."""
        await self.registry.initialize()

    async def route_chat_completion(
        self,
        messages: List[Dict[str, Any]],
        model: Optional[str] = None,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
        provider_preference: Optional[str] = None,
        budget_limit: Optional[float] = None,
        fallback_enabled: bool = True,
        **kwargs: Any,
    ) -> Dict[str, Any]:
        """Route chat completion request."""
        start_time = time.time()

        try:
            # Select provider
            strategy = "cost_optimized" if provider_preference == "cost_optimized" else "auto"
            provider = await self.selector.select_provider(
                strategy=strategy,
                provider_preference=provider_preference,
                budget_limit=budget_limit,
                model=model,
            )

            # Execute with failover
            async def operation(adapter, **op_kwargs):
                return await adapter.chat_completion(**op_kwargs)

            result, used_provider = await self.failover.execute_with_failover(
                operation=operation,
                provider=provider,
                fallback_enabled=fallback_enabled,
                messages=messages,
                model=model,
                temperature=temperature,
                max_tokens=max_tokens,
                **kwargs,
            )

            # Calculate cost
            usage = result.get("usage", {})
            prompt_tokens = usage.get("prompt_tokens", 0)
            completion_tokens = usage.get("completion_tokens", 0)

            adapter = self.registry.get_adapter(used_provider.name)
            cost = self.cost_optimizer.calculate_request_cost(
                adapter, used_provider, prompt_tokens, completion_tokens, model or "unknown"
            )

            # Log request
            await self._log_request(
                provider_id=used_provider.id,
                endpoint="chat/completions",
                model=model,
                prompt_tokens=prompt_tokens,
                completion_tokens=completion_tokens,
                cost=cost,
                latency_ms=(time.time() - start_time) * 1000,
                status="success",
            )

            # Add orchestration metadata
            result["provider"] = used_provider.name
            result["cost"] = cost

            return result

        except Exception as e:
            logger.error(f"Error routing chat completion: {str(e)}", exc_info=True)
            await self._log_request(
                provider_id=0,
                endpoint="chat/completions",
                model=model,
                status="error",
                error_message=str(e),
            )
            raise

    async def route_completion(
        self,
        prompt: str,
        model: Optional[str] = None,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
        provider_preference: Optional[str] = None,
        budget_limit: Optional[float] = None,
        fallback_enabled: bool = True,
        **kwargs: Any,
    ) -> Dict[str, Any]:
        """Route text completion request."""
        start_time = time.time()

        try:
            provider = await self.selector.select_provider(
                strategy="auto",
                provider_preference=provider_preference,
                budget_limit=budget_limit,
                model=model,
            )

            async def operation(adapter, **op_kwargs):
                return await adapter.completion(**op_kwargs)

            result, used_provider = await self.failover.execute_with_failover(
                operation=operation,
                provider=provider,
                fallback_enabled=fallback_enabled,
                prompt=prompt,
                model=model,
                temperature=temperature,
                max_tokens=max_tokens,
                **kwargs,
            )

            usage = result.get("usage", {})
            prompt_tokens = usage.get("prompt_tokens", 0)
            completion_tokens = usage.get("completion_tokens", 0)

            adapter = self.registry.get_adapter(used_provider.name)
            cost = self.cost_optimizer.calculate_request_cost(
                adapter, used_provider, prompt_tokens, completion_tokens, model or "unknown"
            )

            await self._log_request(
                provider_id=used_provider.id,
                endpoint="completions",
                model=model,
                prompt_tokens=prompt_tokens,
                completion_tokens=completion_tokens,
                cost=cost,
                latency_ms=(time.time() - start_time) * 1000,
                status="success",
            )

            result["provider"] = used_provider.name
            result["cost"] = cost

            return result

        except Exception as e:
            logger.error(f"Error routing completion: {str(e)}", exc_info=True)
            await self._log_request(
                provider_id=0,
                endpoint="completions",
                model=model,
                status="error",
                error_message=str(e),
            )
            raise

    async def route_embedding(
        self,
        input_text: Union[str, List[str]],
        model: Optional[str] = None,
        provider_preference: Optional[str] = None,
        budget_limit: Optional[float] = None,
        fallback_enabled: bool = True,
        **kwargs: Any,
    ) -> Dict[str, Any]:
        """Route embedding request."""
        start_time = time.time()

        try:
            provider = await self.selector.select_provider(
                strategy="auto",
                provider_preference=provider_preference,
                budget_limit=budget_limit,
                model=model,
            )

            async def operation(adapter, **op_kwargs):
                return await adapter.embedding(**op_kwargs)

            result, used_provider = await self.failover.execute_with_failover(
                operation=operation,
                provider=provider,
                fallback_enabled=fallback_enabled,
                input_text=input_text,
                model=model,
                **kwargs,
            )

            usage = result.get("usage", {})
            prompt_tokens = usage.get("total_tokens", 0)

            adapter = self.registry.get_adapter(used_provider.name)
            cost = self.cost_optimizer.calculate_request_cost(
                adapter, used_provider, prompt_tokens, 0, model or "unknown"
            )

            await self._log_request(
                provider_id=used_provider.id,
                endpoint="embeddings",
                model=model,
                prompt_tokens=prompt_tokens,
                completion_tokens=0,
                cost=cost,
                latency_ms=(time.time() - start_time) * 1000,
                status="success",
            )

            result["provider"] = used_provider.name
            result["cost"] = cost

            return result

        except Exception as e:
            logger.error(f"Error routing embedding: {str(e)}", exc_info=True)
            await self._log_request(
                provider_id=0,
                endpoint="embeddings",
                model=model,
                status="error",
                error_message=str(e),
            )
            raise

    async def _log_request(
        self,
        provider_id: int,
        endpoint: str,
        model: Optional[str] = None,
        prompt_tokens: int = 0,
        completion_tokens: int = 0,
        cost: float = 0.0,
        latency_ms: Optional[float] = None,
        status: str = "success",
        error_message: Optional[str] = None,
    ) -> None:
        """Log request to database."""
        try:
            request_log = RequestLog(
                provider_id=provider_id,
                endpoint=endpoint,
                model=model,
                prompt_tokens=prompt_tokens,
                completion_tokens=completion_tokens,
                total_tokens=prompt_tokens + completion_tokens,
                cost=cost,
                latency_ms=latency_ms,
                status=status,
                error_message=error_message,
            )

            self.db.add(request_log)
            await self.db.commit()

        except Exception as e:
            logger.error(f"Error logging request: {str(e)}", exc_info=True)
            await self.db.rollback()
