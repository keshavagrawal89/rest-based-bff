"""
Cache Middleware - Demonstrates HTTP caching and ETag support in REST.
"""

import hashlib
import json
import logging
from typing import Optional, Dict, Any
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response

logger = logging.getLogger(__name__)

# In-memory cache for demo (would use Redis in production)
_cache: Dict[str, Dict[str, Any]] = {}


class CacheMiddleware(BaseHTTPMiddleware):
    """Middleware to handle caching and ETags."""

    async def dispatch(self, request: Request, call_next):
        response = await call_next(request)
        return response


def get_cache_key(*parts) -> str:
    """Generate cache key from parts."""
    key_data = ":".join(str(part) for part in parts if part is not None)
    return hashlib.md5(key_data.encode()).hexdigest()


async def get_cached_response(key: str) -> Optional[Dict[str, Any]]:
    """Get cached response."""
    cached_item = _cache.get(key)
    if cached_item:
        import time
        if time.time() < cached_item["expires_at"]:
            logger.info(f"Cache hit: {key}")
            return cached_item["data"]
        else:
            # Expired
            del _cache[key]
            logger.info(f"Cache miss (expired): {key}")
    else:
        logger.info(f"Cache miss: {key}")
    return None


async def set_cached_response(key: str, data: Dict[str, Any], ttl: int = 300):
    """Set cached response."""
    import time
    _cache[key] = {
        "data": data,
        "expires_at": time.time() + ttl
    }
    logger.info(f"Cache set: {key} (TTL: {ttl}s)")


def generate_etag(data: Any) -> str:
    """Generate ETag for data."""
    content = json.dumps(data, sort_keys=True, default=str)
    return f'"{hashlib.md5(content.encode()).hexdigest()}"'