"""Google Gemini adapter implementation."""

from typing import Any, Dict, List, Optional, Union

import httpx

from src.adapters.base import BaseAdapter
from src.utils.exceptions import ProviderError
from src.utils.logger import get_logger

logger = get_logger(__name__)

# Google pricing (per 1M tokens) - update as needed
GOOGLE_PRICING = {
    "gemini-pro": {"input": 0.5, "output": 1.5},
    "gemini-pro-vision": {"input": 0.25, "output": 0.5},
}


class GoogleAdapter(BaseAdapter):
    """Google Gemini API adapter."""

    def __init__(self, api_key: str, base_url: Optional[str] = None, config: Optional[Dict] = None):
        """Initialize Google adapter."""
        super().__init__(api_key, base_url, config)
        self.base_url = base_url or "https://generativelanguage.googleapis.com/v1beta"
        self.client = httpx.AsyncClient(
            base_url=self.base_url,
            params={"key": self.api_key},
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
        model = model or "gemini-pro"

        # Convert messages to Google format
        contents = []
        for msg in messages:
            if msg.get("role") != "system":  # Google doesn't use system messages
                contents.append({"role": msg.get("role", "user"), "parts": [{"text": msg.get("content", "")}]})

        payload = {
            "contents": contents,
        }

        if temperature is not None:
            payload["temperature"] = temperature
        if max_tokens is not None:
            payload["maxOutputTokens"] = max_tokens

        for key, value in kwargs.items():
            if value is not None and key not in ["contents", "temperature", "maxOutputTokens"]:
                payload[key] = value

        try:
            response = await self.client.post(f"/models/{model}:generateContent", json=payload)
            response.raise_for_status()
            result = response.json()

            return self.normalize_response(result, model)

        except httpx.HTTPStatusError as e:
            logger.error(f"Google API error: {e.response.text}")
            raise ProviderError(f"Google API error: {e.response.status_code}")
        except Exception as e:
            logger.error(f"Error calling Google: {str(e)}")
            raise ProviderError(f"Error calling Google: {str(e)}")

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
        """Create embeddings."""
        model = model or "embedding-001"

        if isinstance(input_text, str):
            input_text = [input_text]

        payload = {
            "model": f"models/{model}",
            "texts": input_text,
        }

        for key, value in kwargs.items():
            if value is not None:
                payload[key] = value

        try:
            response = await self.client.post("/models/embedding-001:embedContent", json=payload)
            response.raise_for_status()
            result = response.json()

            return self.normalize_response(result, model)

        except httpx.HTTPStatusError as e:
            logger.error(f"Google API error: {e.response.text}")
            raise ProviderError(f"Google API error: {e.response.status_code}")
        except Exception as e:
            logger.error(f"Error calling Google: {str(e)}")
            raise ProviderError(f"Error calling Google: {str(e)}")

    def calculate_cost(
        self,
        prompt_tokens: int,
        completion_tokens: int,
        model: str,
    ) -> float:
        """Calculate cost for a request."""
        pricing = GOOGLE_PRICING.get(model, GOOGLE_PRICING.get("gemini-pro", {"input": 0.5, "output": 1.5}))

        input_cost = (prompt_tokens / 1_000_000) * pricing["input"]
        output_cost = (completion_tokens / 1_000_000) * pricing["output"]

        return input_cost + output_cost

    async def health_check(self) -> bool:
        """Check if provider is healthy."""
        try:
            # List models as health check
            response = await self.client.get("/models", timeout=5.0)
            return response.status_code == 200
        except Exception:
            return False

    def normalize_response(self, response: Dict[str, Any], model: str) -> Dict[str, Any]:
        """Normalize Google response to OpenAI format."""
        # Convert Google format to OpenAI format
        candidates = response.get("candidates", [{}])
        content = candidates[0].get("content", {}) if candidates else {}
        parts = content.get("parts", [{}])
        text = parts[0].get("text", "") if parts else ""

        normalized = {
            "id": response.get("id", f"genorchestrator-{model}"),
            "object": "chat.completion",
            "created": 0,
            "model": model,
            "choices": [
                {
                    "index": 0,
                    "message": {"role": "assistant", "content": text},
                    "finish_reason": candidates[0].get("finishReason", "stop") if candidates else "stop",
                }
            ],
            "usage": {
                "prompt_tokens": response.get("usageMetadata", {}).get("promptTokenCount", 0),
                "completion_tokens": response.get("usageMetadata", {}).get("candidatesTokenCount", 0),
                "total_tokens": response.get("usageMetadata", {}).get("totalTokenCount", 0),
            },
        }

        return normalized
