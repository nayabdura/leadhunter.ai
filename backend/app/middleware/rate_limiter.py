import time
from typing import Dict, List, Tuple
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import JSONResponse
from app.core.config import settings
from app.core.logger import backend_logger


class SlidingWindowRateLimiter:
    """
    Thread-safe in-memory sliding window rate limiter.
    Tracks client request timestamps over a 60-second window.
    """

    def __init__(self):
        # Maps client_id -> list of timestamps
        self._history: Dict[str, List[float]] = {}
        # Track statistics
        self._total_requests_processed = 0
        self._total_requests_throttled = 0

    def _clean_old_requests(self, client_id: str, current_time: float, window_seconds: float = 60.0):
        if client_id in self._history:
            cutoff = current_time - window_seconds
            self._history[client_id] = [ts for ts in self._history[client_id] if ts > cutoff]
            if not self._history[client_id]:
                del self._history[client_id]

    def is_allowed(self, client_id: str, limit: int, window_seconds: float = 60.0) -> Tuple[bool, int, int]:
        """
        Check if a request is allowed.
        Returns:
            (allowed: bool, remaining: int, retry_after: int)
        """
        current_time = time.time()
        self._clean_old_requests(client_id, current_time, window_seconds)

        timestamps = self._history.get(client_id, [])
        current_count = len(timestamps)

        self._total_requests_processed += 1

        if current_count >= limit:
            self._total_requests_throttled += 1
            oldest_ts = timestamps[0]
            retry_after = max(1, int(window_seconds - (current_time - oldest_ts)))
            return False, 0, retry_after

        if client_id not in self._history:
            self._history[client_id] = []
        self._history[client_id].append(current_time)

        remaining = max(0, limit - (current_count + 1))
        return True, remaining, 0

    def get_stats(self) -> dict:
        current_time = time.time()
        # Clean up stale entries
        for cid in list(self._history.keys()):
            self._clean_old_requests(cid, current_time)

        return {
            "active_clients": len(self._history),
            "total_processed": self._total_requests_processed,
            "total_throttled": self._total_requests_throttled,
            "rate_limit_per_minute": settings.RATE_LIMIT_PER_MINUTE,
            "crawler_rate_limit_per_minute": settings.CRAWLER_RATE_LIMIT_PER_MINUTE,
            "enabled": settings.RATE_LIMIT_ENABLED,
        }


rate_limiter = SlidingWindowRateLimiter()


class RateLimitMiddleware(BaseHTTPMiddleware):
    """
    Starlette middleware enforcing rate limits across API endpoints.
    """

    HEAVY_ENDPOINTS = [
        "/api/v1/jobs/industry-search",
        "/api/v1/scraper/crawl",
        "/api/v1/extensions/hunt",
        "/api/v1/leads/batch-verify",
    ]

    EXEMPT_PATHS = [
        "/screenshots",
        "/docs",
        "/openapi.json",
        "/redoc",
        "/api/v1/health",
        "/api/v1/auth/status",
        "/api/v1/auth/rate-limit",
    ]

    async def dispatch(self, request: Request, call_next):
        if not settings.RATE_LIMIT_ENABLED:
            return await call_next(request)

        path = request.url.path

        # Exempt static assets and health checks
        for exempt in self.EXEMPT_PATHS:
            if path.startswith(exempt):
                return await call_next(request)

        # Identify client by API Key header or IP
        api_key = request.headers.get("X-API-Key")
        client_ip = request.client.host if request.client else "127.0.0.1"
        client_id = f"key:{api_key[:12]}" if api_key else f"ip:{client_ip}"

        # Determine limit tier based on endpoint heaviness
        is_heavy = any(path.startswith(heavy) for heavy in self.HEAVY_ENDPOINTS)
        limit = (
            settings.CRAWLER_RATE_LIMIT_PER_MINUTE
            if is_heavy
            else settings.RATE_LIMIT_PER_MINUTE
        )

        allowed, remaining, retry_after = rate_limiter.is_allowed(client_id, limit=limit)

        if not allowed:
            backend_logger.warning(
                f"Rate limit exceeded for client {client_id} on path {path}. Throttled for {retry_after}s."
            )
            return JSONResponse(
                status_code=429,
                content={
                    "detail": "Rate limit exceeded. Too many requests. Please slow down.",
                    "client_id": client_id,
                    "limit_per_minute": limit,
                    "retry_after_seconds": retry_after,
                },
                headers={
                    "X-RateLimit-Limit": str(limit),
                    "X-RateLimit-Remaining": "0",
                    "X-RateLimit-Reset": str(retry_after),
                    "Retry-After": str(retry_after),
                },
            )

        response = await call_next(request)
        response.headers["X-RateLimit-Limit"] = str(limit)
        response.headers["X-RateLimit-Remaining"] = str(remaining)
        return response
