"""Encryption utilities for API keys."""

import base64
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC

from src.utils.config import settings
from src.utils.logger import get_logger

logger = get_logger(__name__)


def _get_encryption_key() -> bytes:
    """Generate encryption key from settings."""
    # Use the API_KEY_ENCRYPTION_KEY from settings
    key = settings.API_KEY_ENCRYPTION_KEY.encode()
    
    # If key is exactly 32 bytes, use it directly
    if len(key) == 32:
        return base64.urlsafe_b64encode(key)
    
    # Otherwise, derive a key using PBKDF2
    kdf = PBKDF2HMAC(
        algorithm=hashes.SHA256(),
        length=32,
        salt=b"genorchestrator_salt",  # In production, use a unique salt per key
        iterations=100000,
    )
    derived_key = kdf.derive(key)
    return base64.urlsafe_b64encode(derived_key)


def encrypt_api_key(api_key: str) -> str:
    """Encrypt an API key."""
    try:
        fernet = Fernet(_get_encryption_key())
        encrypted = fernet.encrypt(api_key.encode())
        return encrypted.decode()
    except Exception as e:
        logger.error(f"Error encrypting API key: {str(e)}")
        raise


def decrypt_api_key(encrypted_key: str) -> str:
    """Decrypt an API key."""
    try:
        fernet = Fernet(_get_encryption_key())
        decrypted = fernet.decrypt(encrypted_key.encode())
        return decrypted.decode()
    except Exception as e:
        logger.error(f"Error decrypting API key: {str(e)}")
        raise
