"""Anthropic adapter implementation."""

from typing import Any, Dict, List, Optional, Union

import httpx

from src.adapters.base import BaseAdapter
from src.utils.exceptions import ProviderError
from src.utils.logger import get_logger

logger = get_logger(__name__)

# Anthropic pricing (per 1M tokens) - update as needed
ANTHROPIC_PRICING = {
    "claude-3-opus": {"input": 15.0, "output": 75.0},
    "claude-3-sonnet": {"input": 3.0, "output": 15.0},
    "claude-3-haiku": {"input": 0.25, "output": 1.25},
    "claude-2.1": {"input": 8.0, "output": 24.0},
    "claude-2.0": {"input": 8.0, "output": 24.0},
}


class AnthropicAdapter(BaseAdapter):
    """Anthropic API adapter."""

    def __init__(self, api_key: str, base_url: Optional[str] = None, config: Optional[Dict] = None):
        """Initialize Anthropic adapter."""
        super().__init__(api_key, base_url, config)
        self.base_url = base_url or "https://api.anthropic.com/v1"
        self.client = httpx.AsyncClient(
            base_url=self.base_url,
            headers={
                "x-api-key": self.api_key,
                "anthropic-version": "2023-06-01",
                "content-type": "application/json",
            },
            timeout=60.0,
        )

    async def chat_completion(
        self,
        messages: List[Dict[str, Any]],
        model: Optional[str] = None,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
        stream: bool = False,
        **kwargs: Any,
    ) -> Dict[str, Any]:
        """Create a chat completion."""
        model = model or "claude-3-sonnet-20240229"

        # Anthropic uses a different message format
        system_message = None
        conversation_messages = []

        for msg in messages:
            if msg.get("role") == "system":
                system_message = msg.get("content")
            else:
                conversation_messages.append(msg)

        payload = {
            "model": model,
            "messages": conversation_messages,
            "max_tokens": max_tokens or 1024,
        }

        if system_message:
            payload["system"] = system_message
        if temperature is not None:
            payload["temperature"] = temperature
        if stream:
            payload["stream"] = True

        for key, value in kwargs.items():
            if value is not None and key not in ["system", "messages", "model", "max_tokens"]:
                payload[key] = value

        try:
            response = await self.client.post("/messages", json=payload)
            response.raise_for_status()
            result = response.json()

            # Normalize to OpenAI format
            return self.normalize_response(result, model)

        except httpx.HTTPStatusError as e:
            logger.error(f"Anthropic API error: {e.response.text}")
            raise ProviderError(f"Anthropic API error: {e.response.status_code}")
        except Exception as e:
            logger.error(f"Error calling Anthropic: {str(e)}")
            raise ProviderError(f"Error calling Anthropic: {str(e)}")

    async def completion(
        self,
        prompt: str,
        model: Optional[str] = None,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
        stream: bool = False,
        **kwargs: Any,
    ) -> Dict[str, Any]:
        """Create a text completion - Anthropic doesn't support this, use chat."""
        # Convert to chat format
        messages = [{"role": "user", "content": prompt}]
        return await self.chat_completion(
            messages=messages,
            model=model,
            temperature=temperature,
            max_tokens=max_tokens,
            stream=stream,
            **kwargs,
        )

    async def embedding(
        self,
        input_text: Union[str, List[str]],
        model: Optional[str] = None,
        **kwargs: Any,
    ) -> Dict[str, Any]:
        """Create embeddings - Anthropic doesn't support embeddings."""
        raise ProviderError("Anthropic does not support embeddings")

    def calculate_cost(
        self,
        prompt_tokens: int,
        completion_tokens: int,
        model: str,
    ) -> float:
        """Calculate cost for a request."""
        # Anthropic pricing is per 1M tokens
        pricing = ANTHROPIC_PRICING.get(model, ANTHROPIC_PRICING.get("claude-3-sonnet", {"input": 3.0, "output": 15.0}))

        input_cost = (prompt_tokens / 1_000_000) * pricing["input"]
        output_cost = (completion_tokens / 1_000_000) * pricing["output"]

        return input_cost + output_cost

    async def health_check(self) -> bool:
        """Check if provider is healthy."""
        try:
            # Simple health check
            response = await self.client.get("/", timeout=5.0)
            return response.status_code in [200, 404]  # 404 is OK for root
        except Exception:
            return False

    def normalize_response(self, response: Dict[str, Any], model: str) -> Dict[str, Any]:
        """Normalize Anthropic response to OpenAI format."""
        # Convert Anthropic format to OpenAI format
        normalized = {
            "id": response.get("id", f"genorchestrator-{model}"),
            "object": "chat.completion",
            "created": response.get("created", 0),
            "model": model,
            "choices": [
                {
                    "index": 0,
                    "message": {
                        "role": "assistant",
                        "content": response.get("content", [{}])[0].get("text", "") if response.get("content") else "",
                    },
                    "finish_reason": response.get("stop_reason", "stop"),
                }
            ],
            "usage": {
                "prompt_tokens": response.get("usage", {}).get("input_tokens", 0),
                "completion_tokens": response.get("usage", {}).get("output_tokens", 0),
                "total_tokens": response.get("usage", {}).get("input_tokens", 0)
                + response.get("usage", {}).get("output_tokens", 0),
            },
        }

        return normalized
