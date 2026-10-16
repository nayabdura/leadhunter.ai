import secrets
from typing import Optional
from fastapi import HTTPException, Security, status
from fastapi.security import APIKeyHeader, HTTPBearer, HTTPAuthorizationCredentials
from app.core.config import settings
from app.core.logger import backend_logger

api_key_header = APIKeyHeader(name="X-API-Key", auto_error=False)
bearer_security = HTTPBearer(auto_error=False)


def generate_secure_api_key(prefix: str = "lh_live_") -> str:
    """Generate a high-entropy cryptographically secure API key."""
    entropy = secrets.token_urlsafe(24)
    return f"{prefix}{entropy}"


def mask_api_key(key: str) -> str:
    """Mask an API key for safe UI display and logging."""
    if not key or len(key) < 10:
        return "••••••••"
    return f"{key[:8]}••••••••{key[-4:]}"


def verify_api_key(api_key: Optional[str]) -> bool:
    """Verify if the provided key matches configured user or admin API keys."""
    if not settings.SECURITY_ENABLED:
        return True

    if not api_key:
        return False

    valid_keys = [settings.API_KEY, settings.ADMIN_API_KEY]
    for valid_key in valid_keys:
        if valid_key and secrets.compare_digest(api_key.strip(), valid_key.strip()):
            return True
    return False


def get_key_role(api_key: Optional[str]) -> str:
    """Determine role associated with a verified API key."""
    if not api_key:
        return "anonymous"
    if settings.ADMIN_API_KEY and secrets.compare_digest(api_key.strip(), settings.ADMIN_API_KEY.strip()):
        return "admin"
    if settings.API_KEY and secrets.compare_digest(api_key.strip(), settings.API_KEY.strip()):
        return "standard_user"
    return "anonymous"


async def require_api_key(
    header_key: Optional[str] = Security(api_key_header),
    bearer_token: Optional[HTTPAuthorizationCredentials] = Security(bearer_security),
) -> str:
    """
    FastAPI security dependency to enforce valid API authentication.
    Accepts credentials via either 'X-API-Key' header or 'Authorization: Bearer <key>'.
    """
    if not settings.SECURITY_ENABLED:
        return "dev-mode-unrestricted"

    candidate_key = header_key
    if not candidate_key and bearer_token:
        candidate_key = bearer_token.credentials

    if not candidate_key or not verify_api_key(candidate_key):
        backend_logger.warning("Unauthorized API access attempt rejected.")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or missing API Security Credentials. Provide a valid 'X-API-Key' header or Bearer token.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    return candidate_key
