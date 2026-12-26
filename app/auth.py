
import os
import secrets

from fastapi import HTTPException, Security, status
from fastapi.security import APIKeyHeader


# Read API keys from .env
API_KEYS = os.getenv("API_KEYS", "")

api_key_header = APIKeyHeader(
    name="X-API-Key",
    auto_error=False
)


def require_api_key(
    api_key: str = Security(api_key_header)
):
    # Support both comma-separated strings and lists
    if isinstance(API_KEYS, str):
        allowed_keys = [
            key.strip()
            for key in API_KEYS.split(",")
            if key.strip()
        ]
    else:
        allowed_keys = [
            str(key).strip()
            for key in API_KEYS
            if str(key).strip()
        ]

    # Validate API key
    if not api_key or not any(
        secrets.compare_digest(api_key, key)
        for key in allowed_keys
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or missing API key"
        )

    return api_key

