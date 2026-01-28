"""Base adapter interface for all providers."""

from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional, Union


class BaseAdapter(ABC):
    """Base class for all provider adapters."""

    def __init__(self, api_key: str, base_url: Optional[str] = None, config: Optional[Dict] = None):
        """Initialize adapter."""
        self.api_key = api_key
        self.base_url = base_url
        self.config = config or {}

    @abstractmethod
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
        pass

    @abstractmethod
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
        pass

    @abstractmethod
    async def embedding(
        self,
        input_text: Union[str, List[str]],
        model: Optional[str] = None,
        **kwargs: Any,
    ) -> Dict[str, Any]:
        """Create embeddings."""
        pass

    @abstractmethod
    def calculate_cost(
        self,
        prompt_tokens: int,
        completion_tokens: int,
        model: str,
    ) -> float:
        """Calculate cost for a request."""
        pass

    @abstractmethod
    async def health_check(self) -> bool:
        """Check if provider is healthy."""
        pass

    def normalize_response(self, response: Dict[str, Any], model: str) -> Dict[str, Any]:
        """Normalize provider response to standard format."""
        # Default implementation - can be overridden
        return response
