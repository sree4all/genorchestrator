"""OpenAI adapter implementation."""

from typing import Any, Dict, List, Optional, Union

import httpx

from src.adapters.base import BaseAdapter
from src.utils.exceptions import ProviderError
from src.utils.logger import get_logger

logger = get_logger(__name__)

# OpenAI pricing (per 1K tokens) - update as needed
OPENAI_PRICING = {
    "gpt-4-turbo-preview": {"input": 0.01, "output": 0.03},
    "gpt-4": {"input": 0.03, "output": 0.06},
    "gpt-3.5-turbo": {"input": 0.0015, "output": 0.002},
    "gpt-3.5-turbo-16k": {"input": 0.003, "output": 0.004},
    "text-embedding-ada-002": {"input": 0.0001, "output": 0.0},
}


class OpenAIAdapter(BaseAdapter):
    """OpenAI API adapter."""

    def __init__(self, api_key: str, base_url: Optional[str] = None, config: Optional[Dict] = None):
        """Initialize OpenAI adapter."""
        super().__init__(api_key, base_url, config)
        self.base_url = base_url or "https://api.openai.com/v1"
        self.client = httpx.AsyncClient(
            base_url=self.base_url,
            headers={"Authorization": f"Bearer {self.api_key}"},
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
        model = model or "gpt-3.5-turbo"

        payload = {
            "model": model,
            "messages": messages,
        }

        if temperature is not None:
            payload["temperature"] = temperature
        if max_tokens is not None:
            payload["max_tokens"] = max_tokens
        if stream:
            payload["stream"] = True

        # Add other parameters
        for key, value in kwargs.items():
            if value is not None:
                payload[key] = value

        try:
            response = await self.client.post("/chat/completions", json=payload)
            response.raise_for_status()
            result = response.json()

            # Normalize response
            return self.normalize_response(result, model)

        except httpx.HTTPStatusError as e:
            logger.error(f"OpenAI API error: {e.response.text}")
            raise ProviderError(f"OpenAI API error: {e.response.status_code}")
        except Exception as e:
            logger.error(f"Error calling OpenAI: {str(e)}")
            raise ProviderError(f"Error calling OpenAI: {str(e)}")

    async def completion(
        self,
        prompt: str,
        model: Optional[str] = None,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
        stream: bool = False,
        **kwargs: Any,
    ) -> Dict[str, Any]:
        """Create a text completion."""
        model = model or "text-davinci-003"

        payload = {
            "model": model,
            "prompt": prompt,
        }

        if temperature is not None:
            payload["temperature"] = temperature
        if max_tokens is not None:
            payload["max_tokens"] = max_tokens
        if stream:
            payload["stream"] = True

        for key, value in kwargs.items():
            if value is not None:
                payload[key] = value

        try:
            response = await self.client.post("/completions", json=payload)
            response.raise_for_status()
            result = response.json()

            return self.normalize_response(result, model)

        except httpx.HTTPStatusError as e:
            logger.error(f"OpenAI API error: {e.response.text}")
            raise ProviderError(f"OpenAI API error: {e.response.status_code}")
        except Exception as e:
            logger.error(f"Error calling OpenAI: {str(e)}")
            raise ProviderError(f"Error calling OpenAI: {str(e)}")

    async def embedding(
        self,
        input_text: Union[str, List[str]],
        model: Optional[str] = None,
        **kwargs: Any,
    ) -> Dict[str, Any]:
        """Create embeddings."""
        model = model or "text-embedding-ada-002"

        payload = {
            "model": model,
            "input": input_text,
        }

        for key, value in kwargs.items():
            if value is not None:
                payload[key] = value

        try:
            response = await self.client.post("/embeddings", json=payload)
            response.raise_for_status()
            result = response.json()

            return self.normalize_response(result, model)

        except httpx.HTTPStatusError as e:
            logger.error(f"OpenAI API error: {e.response.text}")
            raise ProviderError(f"OpenAI API error: {e.response.status_code}")
        except Exception as e:
            logger.error(f"Error calling OpenAI: {str(e)}")
            raise ProviderError(f"Error calling OpenAI: {str(e)}")

    def calculate_cost(
        self,
        prompt_tokens: int,
        completion_tokens: int,
        model: str,
    ) -> float:
        """Calculate cost for a request."""
        pricing = OPENAI_PRICING.get(model, OPENAI_PRICING.get("gpt-3.5-turbo", {"input": 0.0015, "output": 0.002}))

        input_cost = (prompt_tokens / 1000) * pricing["input"]
        output_cost = (completion_tokens / 1000) * pricing["output"]

        return input_cost + output_cost

    async def health_check(self) -> bool:
        """Check if provider is healthy."""
        try:
            # Simple health check - try to list models
            response = await self.client.get("/models", timeout=5.0)
            return response.status_code == 200
        except Exception:
            return False

    def normalize_response(self, response: Dict[str, Any], model: str) -> Dict[str, Any]:
        """Normalize OpenAI response to standard format."""
        # OpenAI responses are already in the standard format
        return response
