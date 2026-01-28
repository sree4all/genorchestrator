"""Response schemas - OpenAI compatible."""

from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field


class Choice(BaseModel):
    """Chat completion choice."""

    index: int
    message: Dict[str, Any]
    finish_reason: Optional[str] = None


class Usage(BaseModel):
    """Token usage information."""

    prompt_tokens: int = 0
    completion_tokens: int = 0
    total_tokens: int = 0


class ChatCompletionResponse(BaseModel):
    """Chat completion response - OpenAI compatible."""

    id: str
    object: str = "chat.completion"
    created: int
    model: str
    choices: List[Choice]
    usage: Usage

    # Orchestration-specific fields
    provider: Optional[str] = Field(None, description="Provider used")
    cost: Optional[float] = Field(None, description="Request cost")
    latency_ms: Optional[float] = Field(None, description="Request latency in milliseconds")


class CompletionResponse(BaseModel):
    """Text completion response - OpenAI compatible."""

    id: str
    object: str = "text_completion"
    created: int
    model: str
    choices: List[Dict[str, Any]]
    usage: Usage

    # Orchestration-specific fields
    provider: Optional[str] = None
    cost: Optional[float] = None
    latency_ms: Optional[float] = None


class EmbeddingResponse(BaseModel):
    """Embedding response - OpenAI compatible."""

    object: str = "list"
    data: List[Dict[str, Any]]
    model: str
    usage: Usage

    # Orchestration-specific fields
    provider: Optional[str] = None
    cost: Optional[float] = None
    latency_ms: Optional[float] = None


class HealthResponse(BaseModel):
    """Health check response."""

    status: str
    version: str
    database: str
    redis: str
    providers: Dict[str, str]  # provider_name: status


class ErrorResponse(BaseModel):
    """Error response."""

    error: Dict[str, Any]
