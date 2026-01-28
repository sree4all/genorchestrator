"""Team model."""

from sqlalchemy import Column, Float, Integer, String
from sqlalchemy.orm import relationship

from src.models.database import Base, TimestampMixin


class Team(Base, TimestampMixin):
    """Team model."""

    __tablename__ = "teams"

    name = Column(String(255), unique=True, nullable=False, index=True)
    description = Column(String(500), nullable=True)

    # Budget and limits
    budget_limit = Column(Float, default=0.0)  # 0 = unlimited
    budget_used = Column(Float, default=0.0)

    # Relationships
    members = relationship("User", back_populates="team")

    def to_dict(self) -> dict:
        """Convert to dictionary."""
        return {
            "id": self.id,
            "name": self.name,
            "description": self.description,
            "budget_limit": self.budget_limit,
            "budget_used": self.budget_used,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
