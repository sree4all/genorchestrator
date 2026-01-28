"""User model."""

from sqlalchemy import Boolean, Column, Float, ForeignKey, Integer, String
from sqlalchemy.orm import relationship

from src.models.database import Base, TimestampMixin


class User(Base, TimestampMixin):
    """User model."""

    __tablename__ = "users"

    email = Column(String(255), unique=True, nullable=False, index=True)
    api_key_hash = Column(String(255), unique=True, nullable=False, index=True)
    name = Column(String(255), nullable=True)

    # Budget and limits
    budget_limit = Column(Float, default=0.0)  # 0 = unlimited
    budget_used = Column(Float, default=0.0)
    rate_limit_requests = Column(Integer, default=100)  # per window
    rate_limit_window = Column(Integer, default=60)  # seconds

    # Team
    team_id = Column(Integer, ForeignKey("teams.id"), nullable=True)
    team = relationship("Team", back_populates="members")

    # Status
    is_active = Column(Boolean, default=True)
    is_admin = Column(Boolean, default=False)

    # Relationships
    requests = relationship("RequestLog", back_populates="user")

    def to_dict(self) -> dict:
        """Convert to dictionary."""
        return {
            "id": self.id,
            "email": self.email,
            "name": self.name,
            "team_id": self.team_id,
            "budget_limit": self.budget_limit,
            "budget_used": self.budget_used,
            "is_active": self.is_active,
            "is_admin": self.is_admin,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
