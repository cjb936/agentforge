"""
Caching utilities
"""

import json
import hashlib
from typing import Any, Optional
import redis.asyncio as redis
import structlog

from core.config import settings

logger = structlog.get_logger()

# Global Redis client
_redis_client: Optional[redis.Redis] = None


async def get_redis_client() -> redis.Redis:
    """Get or create Redis client"""
    global _redis_client
    if _redis_client is None:
        _redis_client = await redis.from_url(
            settings.REDIS_URL,
            decode_responses=True
        )
    return _redis_client


async def cache_get(key: str, default: Any = None) -> Any:
    """Get value from cache"""
    try:
        client = await get_redis_client()
        value = await client.get(key)
        if value:
            return json.loads(value)
        return default
    except Exception as e:
        logger.warning("cache_get_failed", key=key, error=str(e))
        return default


async def cache_set(key: str, value: Any, ttl: int = 3600):
    """Set value in cache with TTL"""
    try:
        client = await get_redis_client()
        await client.setex(
            key,
            ttl,
            json.dumps(value)
        )
    except Exception as e:
        logger.warning("cache_set_failed", key=key, error=str(e))


async def cache_delete(key: str):
    """Delete key from cache"""
    try:
        client = await get_redis_client()
        await client.delete(key)
    except Exception as e:
        logger.warning("cache_delete_failed", key=key, error=str(e))


def cache_key(*parts: str) -> str:
    """Generate cache key from parts"""
    return ":".join(["agentforge"] + list(parts))


def cache_key_hash(*parts: str) -> str:
    """Generate hashed cache key"""
    key = cache_key(*parts)
    return hashlib.md5(key.encode()).hexdigest()

