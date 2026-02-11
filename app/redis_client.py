"""
Redis connection
"""
from typing import Optional

import redis.asyncio as redis

from app.config import get_settings

_settings = get_settings()
_redis_pool: Optional[redis.Redis] = None


async def get_redis() -> redis.Redis:
    """Get Redis connection"""
    global _redis_pool
    if _redis_pool is None:
        _redis_pool = redis.from_url(
            _settings.REDIS_URL,
            encoding="utf-8",
            decode_responses=True,
        )
    return _redis_pool


async def close_redis():
    """Close Redis connection"""
    global _redis_pool
    if _redis_pool:
        await _redis_pool.close()
        _redis_pool = None
