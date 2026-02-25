"""Authentication utilities."""
from fastapi import Security, HTTPException, status
from fastapi.security import APIKeyHeader
import os


api_key_header = APIKeyHeader(name="X-API-Key", auto_error=False)


def verify_api_key(api_key: str = Security(api_key_header)) -> str:
    """Verify API key from header."""
    expected_key = os.getenv("API_KEY")
    if not expected_key:
        # In development, allow requests without key
        # In production, API_KEY must be set
        return "dev"
    
    if api_key != expected_key:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid API key"
        )
    
    return api_key
