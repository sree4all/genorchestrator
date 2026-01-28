"""Authentication middleware."""

from typing import Optional

from fastapi import Depends, Header, HTTPException, status
from fastapi.security import APIKeyHeader
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.db.session import get_db
from src.models.user import User
from src.utils.api_key import hash_api_key
from src.utils.exceptions import AuthenticationError

api_key_header = APIKeyHeader(name="Authorization", auto_error=False)


async def get_api_key(
    authorization: Optional[str] = Header(None),
    db: AsyncSession = Depends(get_db),
) -> str:
    """Extract and validate API key from Authorization header."""
    if not authorization:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing Authorization header",
        )

    # Support both "Bearer <token>" and direct API key
    if authorization.startswith("Bearer "):
        api_key = authorization.replace("Bearer ", "").strip()
    elif authorization.startswith("ApiKey "):
        api_key = authorization.replace("ApiKey ", "").strip()
    else:
        api_key = authorization.strip()

    if not api_key:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid API key format",
        )

    # Validate API key against database
    api_key_hash = hash_api_key(api_key)
    result = await db.execute(
        select(User).where(
            User.api_key_hash == api_key_hash,
            User.is_active == True,
        )
    )
    user = result.scalar_one_or_none()

    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid API key",
        )

    return api_key


async def get_current_user(
    api_key: str = Depends(get_api_key),
    db: AsyncSession = Depends(get_db),
) -> User:
    """Get current user from API key."""
    api_key_hash = hash_api_key(api_key)
    result = await db.execute(
        select(User).where(
            User.api_key_hash == api_key_hash,
            User.is_active == True,
        )
    )
    user = result.scalar_one_or_none()

    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid API key",
        )

    return user
