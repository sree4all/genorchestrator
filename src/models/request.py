"""Request log model."""

from sqlalchemy import Column, Float, ForeignKey, Integer, JSON, String, Text
from sqlalchemy.orm import relationship

from src.models.database import Base, TimestampMixin


class RequestLog(Base, TimestampMixin):
    """Request log model for tracking API usage."""

    __tablename__ = "requests"

    # User and provider
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True, index=True)
    provider_id = Column(Integer, ForeignKey("providers.id"), nullable=False, index=True)

    # Request details
    endpoint = Column(String(100), nullable=False)
    model = Column(String(100), nullable=True)
    prompt_tokens = Column(Integer, default=0)
    completion_tokens = Column(Integer, default=0)
    total_tokens = Column(Integer, default=0)

    # Cost and performance
    cost = Column(Float, default=0.0)
    latency_ms = Column(Float, nullable=True)

    # Status
    status = Column(String(20), nullable=False)  # success, error, timeout
    error_message = Column(Text, nullable=True)

    # Request/Response (optional, for debugging)
    request_body = Column(JSON, nullable=True)
    response_body = Column(JSON, nullable=True)

    # Relationships
    user = relationship("User", back_populates="requests")
    provider = relationship("Provider", back_populates="requests")

    def to_dict(self) -> dict:
        """Convert to dictionary."""
        return {
            "id": self.id,
            "user_id": self.user_id,
            "provider_id": self.provider_id,
            "endpoint": self.endpoint,
            "model": self.model,
            "prompt_tokens": self.prompt_tokens,
            "completion_tokens": self.completion_tokens,
            "total_tokens": self.total_tokens,
            "cost": self.cost,
            "latency_ms": self.latency_ms,
            "status": self.status,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
