"""API key generation and management utilities."""

import hashlib
import secrets
from typing import Optional


def generate_api_key(prefix: str = "go_") -> str:
    """Generate a new API key."""
    # Generate a secure random token
    token = secrets.token_urlsafe(32)
    return f"{prefix}{token}"


def validate_api_key_format(api_key: str) -> bool:
    """Validate API key format."""
    if not api_key or len(api_key) < 20:
        return False
    return True


def hash_api_key(api_key: str) -> str:
    """Hash an API key for storage/comparison."""
    return hashlib.sha256(api_key.encode()).hexdigest()


def get_api_key_hash(api_key: str) -> str:
    """Get hash of API key for storage."""
    return hash_api_key(api_key)
