"""Simple in-memory sliding-window rate limiter for expensive endpoints."""
from __future__ import annotations

import time
from collections import defaultdict, deque
from threading import Lock

from fastapi import HTTPException, Request

from app.core.config import settings

_hits: dict[str, deque[float]] = defaultdict(deque)
_lock = Lock()


async def rate_limit(request: Request) -> None:
    """FastAPI dependency limiting requests per client IP per minute."""
    limit = settings.rate_limit_per_minute
    if limit <= 0:
        return
    client = request.client.host if request.client else "unknown"
    now = time.monotonic()
    with _lock:
        window = _hits[client]
        while window and now - window[0] > 60:
            window.popleft()
        if len(window) >= limit:
            raise HTTPException(
                status_code=429,
                detail=f"Rate limit exceeded ({limit} requests/minute). Please retry shortly.",
                headers={"Retry-After": "60"},
            )
        window.append(now)
