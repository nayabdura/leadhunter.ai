import pytest
import time
from fastapi.testclient import TestClient
from app.main import app
from app.core.config import settings
from app.core.security import verify_api_key, mask_api_key, get_key_role, generate_secure_api_key
from app.middleware.rate_limiter import SlidingWindowRateLimiter


def test_api_key_verification():
    assert verify_api_key(settings.API_KEY) is True
    assert verify_api_key(settings.ADMIN_API_KEY) is True
    assert verify_api_key("wrong_invalid_key_12345") is False
    assert verify_api_key("") is False
    assert verify_api_key(None) is False


def test_api_key_role_and_masking():
    assert get_key_role(settings.ADMIN_API_KEY) == "admin"
    assert get_key_role(settings.API_KEY) == "standard_user"
    assert get_key_role("random_token") == "anonymous"

    masked = mask_api_key("lh_live_abcdef1234567890xyz")
    assert masked.startswith("lh_live_")
    assert masked.endswith("0xyz")
    assert "••••••••" in masked


def test_generate_secure_api_key():
    key1 = generate_secure_api_key("prod_key_")
    key2 = generate_secure_api_key("prod_key_")
    assert key1.startswith("prod_key_")
    assert key2.startswith("prod_key_")
    assert key1 != key2
    assert len(key1) > 25


def test_sliding_window_rate_limiter():
    limiter = SlidingWindowRateLimiter()
    client = "test_client_rate_1"
    limit = 5

    # First 5 should succeed
    for i in range(5):
        allowed, remaining, retry_after = limiter.is_allowed(client, limit=limit, window_seconds=2.0)
        assert allowed is True
        assert remaining == limit - (i + 1)
        assert retry_after == 0

    # 6th request should be throttled
    allowed, remaining, retry_after = limiter.is_allowed(client, limit=limit, window_seconds=2.0)
    assert allowed is False
    assert remaining == 0
    assert retry_after > 0


def test_auth_verify_endpoint():
    client = TestClient(app)

    # Valid key check
    res_valid = client.post("/api/v1/auth/verify-key", json={"api_key": settings.API_KEY})
    assert res_valid.status_code == 200
    data = res_valid.json()
    assert data["valid"] is True
    assert data["role"] == "standard_user"
    assert "lh_live_" in data["key_preview"]

    # Invalid key check
    res_invalid = client.post("/api/v1/auth/verify-key", json={"api_key": "bad_key_999"})
    assert res_invalid.status_code == 200
    data_inv = res_invalid.json()
    assert data_inv["valid"] is False
    assert data_inv["role"] == "unauthorized"


def test_security_status_and_headers():
    client = TestClient(app)
    res = client.get("/api/v1/auth/status")
    assert res.status_code == 200
    data = res.json()
    assert data["security_enabled"] is True
    assert data["rate_limiting_enabled"] is True
    assert data["rate_limit_per_minute"] == 120

    # Check security headers
    assert res.headers.get("x-content-type-options") == "nosniff"
    assert res.headers.get("x-frame-options") == "DENY"
    assert res.headers.get("x-xss-protection") == "1; mode=block"


def test_rate_limit_headers_on_standard_endpoint():
    client = TestClient(app)
    res = client.get("/api/v1/leads/")
    assert res.status_code == 200
    assert "x-ratelimit-limit" in res.headers
    assert "x-ratelimit-remaining" in res.headers
