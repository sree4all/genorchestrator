"""Request schemas - OpenAI compatible."""

from typing import Any, Dict, List, Optional, Union

from pydantic import BaseModel, Field


class Message(BaseModel):
    """Chat message."""

    role: str = Field(..., description="Message role: system, user, assistant")
    content: Union[str, List[Dict[str, Any]]] = Field(..., description="Message content")


class ChatCompletionRequest(BaseModel):
    """Chat completion request - OpenAI compatible."""

    model: Optional[str] = Field(None, description="Model name (optional, will auto-select)")
    messages: List[Message] = Field(..., description="Chat messages")
    temperature: Optional[float] = Field(1.0, ge=0.0, le=2.0)
    top_p: Optional[float] = Field(1.0, ge=0.0, le=1.0)
    n: Optional[int] = Field(1, ge=1, le=128)
    stream: Optional[bool] = Field(False, description="Stream responses")
    stop: Optional[Union[str, List[str]]] = None
    max_tokens: Optional[int] = Field(None, ge=1)
    presence_penalty: Optional[float] = Field(0.0, ge=-2.0, le=2.0)
    frequency_penalty: Optional[float] = Field(0.0, ge=-2.0, le=2.0)
    user: Optional[str] = None

    # Orchestration-specific options
    provider_preference: Optional[str] = Field(
        None, description="Preferred provider: openai, anthropic, google, auto, cost_optimized"
    )
    budget_limit: Optional[float] = Field(None, description="Maximum cost per request")
    fallback_enabled: Optional[bool] = Field(True, description="Enable automatic failover")


class CompletionRequest(BaseModel):
    """Text completion request - OpenAI compatible."""

    model: Optional[str] = Field(None, description="Model name (optional, will auto-select)")
    prompt: Union[str, List[str]] = Field(..., description="Prompt text")
    temperature: Optional[float] = Field(1.0, ge=0.0, le=2.0)
    top_p: Optional[float] = Field(1.0, ge=0.0, le=1.0)
    n: Optional[int] = Field(1, ge=1, le=128)
    stream: Optional[bool] = Field(False, description="Stream responses")
    stop: Optional[Union[str, List[str]]] = None
    max_tokens: Optional[int] = Field(16, ge=1)
    presence_penalty: Optional[float] = Field(0.0, ge=-2.0, le=2.0)
    frequency_penalty: Optional[float] = Field(0.0, ge=-2.0, le=2.0)
    user: Optional[str] = None

    # Orchestration-specific options
    provider_preference: Optional[str] = None
    budget_limit: Optional[float] = None
    fallback_enabled: Optional[bool] = True


class EmbeddingRequest(BaseModel):
    """Embedding request - OpenAI compatible."""

    model: Optional[str] = Field(None, description="Model name (optional, will auto-select)")
    input: Union[str, List[str]] = Field(..., description="Text to embed")
    user: Optional[str] = None

    # Orchestration-specific options
    provider_preference: Optional[str] = None
    budget_limit: Optional[float] = None
    fallback_enabled: Optional[bool] = True
