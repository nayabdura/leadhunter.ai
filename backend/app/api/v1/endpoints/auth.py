from typing import Optional
from fastapi import APIRouter, Header, HTTPException, status
from pydantic import BaseModel, Field
from app.core.config import settings
from app.core.security import verify_api_key, mask_api_key, get_key_role, generate_secure_api_key
from app.middleware.rate_limiter import rate_limiter

router = APIRouter()


class VerifyKeyRequest(BaseModel):
    api_key: str = Field(..., description="API key to verify")


class VerifyKeyResponse(BaseModel):
    valid: bool
    role: str
    key_preview: str
    message: str


class GenerateKeyResponse(BaseModel):
    new_api_key: str
    key_preview: str
    algorithm: str
    instructions: str


class SecurityStatusResponse(BaseModel):
    security_enabled: bool
    configured_key_preview: str
    admin_key_preview: str
    rate_limiting_enabled: bool
    rate_limit_per_minute: int
    crawler_rate_limit_per_minute: int
    telemetry: dict


@router.post("/verify-key", response_model=VerifyKeyResponse)
async def verify_key(
    payload: Optional[VerifyKeyRequest] = None,
    x_api_key: Optional[str] = Header(None),
):
    """
    Verify whether an API key is valid, returning its role and masked preview.
    Accepts key via request body or 'X-API-Key' header.
    """
    key_to_check = payload.api_key if payload and payload.api_key else x_api_key
    if not key_to_check:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No API key provided. Include 'api_key' in body or 'X-API-Key' header.",
        )

    is_valid = verify_api_key(key_to_check)
    role = get_key_role(key_to_check)
    masked = mask_api_key(key_to_check)

    if not is_valid:
        return VerifyKeyResponse(
            valid=False,
            role="unauthorized",
            key_preview=masked,
            message="Invalid API Key. Authentication rejected.",
        )

    return VerifyKeyResponse(
        valid=True,
        role=role,
        key_preview=masked,
        message="Authentication successful. API credentials verified.",
    )


@router.get("/status", response_model=SecurityStatusResponse)
async def get_security_status():
    """
    Retrieve system security and rate limit telemetry.
    """
    stats = rate_limiter.get_stats()
    return SecurityStatusResponse(
        security_enabled=settings.SECURITY_ENABLED,
        configured_key_preview=mask_api_key(settings.API_KEY),
        admin_key_preview=mask_api_key(settings.ADMIN_API_KEY),
        rate_limiting_enabled=settings.RATE_LIMIT_ENABLED,
        rate_limit_per_minute=settings.RATE_LIMIT_PER_MINUTE,
        crawler_rate_limit_per_minute=settings.CRAWLER_RATE_LIMIT_PER_MINUTE,
        telemetry=stats,
    )


@router.get("/rate-limit")
async def get_client_rate_limit(x_api_key: Optional[str] = Header(None)):
    """
    Get live rate limit status and metrics.
    """
    stats = rate_limiter.get_stats()
    return {
        "status": "healthy",
        "rate_limiting_active": settings.RATE_LIMIT_ENABLED,
        "standard_quota": f"{settings.RATE_LIMIT_PER_MINUTE} req/min",
        "crawler_quota": f"{settings.CRAWLER_RATE_LIMIT_PER_MINUTE} req/min",
        "telemetry": stats,
    }


@router.post("/generate-key", response_model=GenerateKeyResponse)
async def generate_new_key(prefix: str = "lh_live_"):
    """
    Generate a new high-entropy API key for production deployment.
    """
    new_key = generate_secure_api_key(prefix=prefix)
    return GenerateKeyResponse(
        new_api_key=new_key,
        key_preview=mask_api_key(new_key),
        algorithm="CSPRNG (Secrets Token URLSafe 24-bytes)",
        instructions="Store this key securely. Set API_KEY in your .env or backend config to enforce it.",
    )
