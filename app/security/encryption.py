"""Encryption utilities for sensitive data."""
from cryptography.fernet import Fernet
import os
import base64


def get_encryption_key() -> bytes:
    """Get or generate encryption key from environment."""
    key = os.getenv("ENCRYPTION_KEY")
    if not key:
        # In production, this should be set in environment
        # For development, generate a key (NOT for production use)
        key = Fernet.generate_key().decode()
        print(f"WARNING: Generated encryption key. Set ENCRYPTION_KEY in production!")
    else:
        key = key.encode()
    return key


def encrypt_value(value: str) -> str:
    """Encrypt a string value."""
    if not value:
        return value
    f = Fernet(get_encryption_key())
    encrypted = f.encrypt(value.encode())
    return base64.b64encode(encrypted).decode()


def decrypt_value(encrypted_value: str) -> str:
    """Decrypt a string value."""
    if not encrypted_value:
        return encrypted_value
    f = Fernet(get_encryption_key())
    decoded = base64.b64decode(encrypted_value.encode())
    decrypted = f.decrypt(decoded)
    return decrypted.decode()
