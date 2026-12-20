"""In-memory sliding-window rate limiter + body-size guard. No Redis needed."""
import time
from collections import deque

from fastapi import Request
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware

from app.config import settings

_buckets: dict[str, deque[float]] = {}
AI_PATH_MARKERS = ("generate-question", "/report/generate", "/blueprint/generate", "/api/stt")
SKIP_PREFIXES = ("/healthz", "/api/health", "/")

def _is_allowed(key: str, limit: int, window_seconds: float = 60.0, now: float | None = None) -> bool:
    now = now if now is not None else time.monotonic()
    bucket = _buckets.setdefault(key, deque())
    while bucket and bucket[0] <= now - window_seconds:
        bucket.popleft()
    if len(bucket) >= limit:
        return False
    bucket.append(now)
    return True

def reset_rate_limits() -> None:
    _buckets.clear()

def check_rate_limit(key: str, limit: int, window_seconds: float = 60.0) -> bool:
    return _is_allowed(key, limit, window_seconds)

class RateLimitMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        if not settings.RATE_LIMIT_ENABLED:
            return await call_next(request)
        path = request.url.path
        if path in SKIP_PREFIXES or path.startswith("/api/health"):
            return await call_next(request)

        content_length = request.headers.get("content-length")
        if content_length and content_length.isdigit():
            if not path.startswith("/api/stt") and int(content_length) > settings.RATE_LIMIT_MAX_BODY_BYTES:
                return JSONResponse(status_code=413, content={"detail": "Request body too large"})

        client_ip = request.client.host if request.client else "unknown"
        if any(m in path for m in AI_PATH_MARKERS):
            key = f"ai:{client_ip}"
            limit = settings.RATE_LIMIT_AI_REQUESTS_PER_MINUTE
        else:
            key = f"api:{client_ip}"
            limit = settings.RATE_LIMIT_REQUESTS_PER_MINUTE

        if not _is_allowed(key, limit):
            return JSONResponse(
                status_code=429,
                content={"detail": "Rate limit exceeded. Try again in a minute."},
                headers={"Retry-After": "60"},
            )
        return await call_next(request)