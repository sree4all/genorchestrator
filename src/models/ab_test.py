"""A/B test models."""

from enum import Enum
from sqlalchemy import Boolean, Column, Float, ForeignKey, Integer, JSON, String, Text
from sqlalchemy.orm import relationship

from src.models.database import Base, TimestampMixin


class ABTestStatus(str, Enum):
    """A/B test status."""

    DRAFT = "draft"
    RUNNING = "running"
    PAUSED = "paused"
    COMPLETED = "completed"
    CANCELLED = "cancelled"


class ABTest(Base, TimestampMixin):
    """A/B test model."""

    __tablename__ = "ab_tests"

    name = Column(String(255), nullable=False, index=True)
    description = Column(Text, nullable=True)
    status = Column(String(20), default=ABTestStatus.DRAFT.value, nullable=False)

    # Traffic split configuration
    traffic_split = Column(JSON, nullable=False)  # {"variant_a": 50, "variant_b": 50}

    # Test criteria
    min_samples = Column(Integer, default=100)  # Minimum samples per variant
    confidence_level = Column(Float, default=0.95)  # Statistical confidence

    # Relationships
    variants = relationship("ABTestVariant", back_populates="ab_test", cascade="all, delete-orphan")
    results = relationship("ABTestResult", back_populates="ab_test", cascade="all, delete-orphan")

    def to_dict(self) -> dict:
        """Convert to dictionary."""
        return {
            "id": self.id,
            "name": self.name,
            "description": self.description,
            "status": self.status,
            "traffic_split": self.traffic_split,
            "min_samples": self.min_samples,
            "confidence_level": self.confidence_level,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }


class ABTestVariant(Base, TimestampMixin):
    """A/B test variant configuration."""

    __tablename__ = "ab_test_variants"

    ab_test_id = Column(Integer, ForeignKey("ab_tests.id"), nullable=False, index=True)
    name = Column(String(100), nullable=False)  # e.g., "variant_a", "variant_b"
    provider_id = Column(Integer, ForeignKey("providers.id"), nullable=False)
    model = Column(String(100), nullable=True)
    config = Column(JSON, nullable=True, default=dict)  # Model-specific config

    # Relationships
    ab_test = relationship("ABTest", back_populates="variants")

    def to_dict(self) -> dict:
        """Convert to dictionary."""
        return {
            "id": self.id,
            "ab_test_id": self.ab_test_id,
            "name": self.name,
            "provider_id": self.provider_id,
            "model": self.model,
            "config": self.config,
        }


class ABTestResult(Base, TimestampMixin):
    """A/B test result tracking."""

    __tablename__ = "ab_test_results"

    ab_test_id = Column(Integer, ForeignKey("ab_tests.id"), nullable=False, index=True)
    variant_name = Column(String(100), nullable=False, index=True)
    request_id = Column(Integer, ForeignKey("requests.id"), nullable=True)

    # Metrics
    latency_ms = Column(Float, nullable=True)
    tokens_used = Column(Integer, default=0)
    cost = Column(Float, default=0.0)
    quality_score = Column(Float, nullable=True)  # User-provided or calculated
    success = Column(Boolean, default=True)

    # Relationships
    ab_test = relationship("ABTest", back_populates="results")

    def to_dict(self) -> dict:
        """Convert to dictionary."""
        return {
            "id": self.id,
            "ab_test_id": self.ab_test_id,
            "variant_name": self.variant_name,
            "request_id": self.request_id,
            "latency_ms": self.latency_ms,
            "tokens_used": self.tokens_used,
            "cost": self.cost,
            "quality_score": self.quality_score,
            "success": self.success,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
