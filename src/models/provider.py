"""Provider model."""

from enum import Enum
from typing import Any, Dict, Optional
from datetime import datetime

from sqlalchemy import JSON, Boolean, Column, DateTime, Float, Integer, String, Text
from sqlalchemy.orm import relationship

from src.models.database import Base, TimestampMixin


class ProviderType(str, Enum):
    """Provider types."""

    OPENAI = "openai"
    ANTHROPIC = "anthropic"
    GOOGLE = "google"
    OPEN_SOURCE = "open_source"


class ProviderStatus(str, Enum):
    """Provider health status."""

    HEALTHY = "healthy"
    DEGRADED = "degraded"
    UNHEALTHY = "unhealthy"
    UNKNOWN = "unknown"


class Provider(Base, TimestampMixin):
    """Provider model."""

    __tablename__ = "providers"

    name = Column(String(100), unique=True, nullable=False, index=True)
    type = Column(String(50), nullable=False)
    api_key_encrypted = Column(Text, nullable=True)  # Encrypted API key
    base_url = Column(String(500), nullable=True)  # Custom base URL
    config = Column(JSON, nullable=True, default=dict)  # Provider-specific config

    # Health and status
    status = Column(String(20), default=ProviderStatus.UNKNOWN.value, nullable=False)
    last_health_check = Column(DateTime(timezone=True), nullable=True)
    health_check_interval = Column(Integer, default=60)  # seconds

    # Cost tracking
    cost_per_1k_tokens_input = Column(Float, default=0.0)
    cost_per_1k_tokens_output = Column(Float, default=0.0)

    # Features
    supports_streaming = Column(Boolean, default=True)
    supports_embeddings = Column(Boolean, default=False)
    supports_vision = Column(Boolean, default=False)

    # Priority and routing
    priority = Column(Integer, default=0)  # Higher = more preferred
    enabled = Column(Boolean, default=True)

    # Relationships
    requests = relationship("RequestLog", back_populates="provider")
    analytics = relationship("Analytics", back_populates="provider")

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "id": self.id,
            "name": self.name,
            "type": self.type,
            "status": self.status,
            "enabled": self.enabled,
            "priority": self.priority,
            "supports_streaming": self.supports_streaming,
            "supports_embeddings": self.supports_embeddings,
            "supports_vision": self.supports_vision,
            "cost_per_1k_tokens_input": self.cost_per_1k_tokens_input,
            "cost_per_1k_tokens_output": self.cost_per_1k_tokens_output,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }
