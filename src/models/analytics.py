"""Analytics model."""

from sqlalchemy import Column, Date, Float, ForeignKey, Integer, PrimaryKeyConstraint
from sqlalchemy.orm import relationship

from src.models.database import Base


class Analytics(Base):
    """Daily analytics aggregation."""

    __tablename__ = "analytics"
    __table_args__ = (
        PrimaryKeyConstraint('date', 'provider_id'),
    )

    date = Column(Date, nullable=False, index=True)
    provider_id = Column(Integer, ForeignKey("providers.id"), nullable=False, index=True)

    # Metrics
    total_requests = Column(Integer, default=0)
    successful_requests = Column(Integer, default=0)
    failed_requests = Column(Integer, default=0)
    total_tokens = Column(Integer, default=0)
    total_cost = Column(Float, default=0.0)
    avg_latency_ms = Column(Float, default=0.0)

    # Relationships
    provider = relationship("Provider", back_populates="analytics")

    def to_dict(self) -> dict:
        """Convert to dictionary."""
        return {
            "date": self.date.isoformat() if self.date else None,
            "provider_id": self.provider_id,
            "total_requests": self.total_requests,
            "successful_requests": self.successful_requests,
            "failed_requests": self.failed_requests,
            "total_tokens": self.total_tokens,
            "total_cost": self.total_cost,
            "avg_latency_ms": self.avg_latency_ms,
        }
