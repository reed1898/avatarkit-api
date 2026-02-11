"""
Quota management service
"""
from datetime import datetime, timedelta
from typing import List

from app.config import get_settings
from app.redis_client import get_redis
from app.schemas import QuotaDetail

settings = get_settings()

# Quota limits by plan
QUOTA_LIMITS = {
    "free": {
        "image": settings.QUOTA_FREE_IMAGES,
        "voice": settings.QUOTA_FREE_VOICE_SECONDS,
        "video": settings.QUOTA_FREE_VIDEOS,
    },
    "lite": {
        "image": settings.QUOTA_LITE_IMAGES,
        "voice": settings.QUOTA_LITE_VOICE_SECONDS,
        "video": settings.QUOTA_LITE_VIDEOS,
    },
    "pro": {
        "image": settings.QUOTA_PRO_IMAGES,
        "voice": settings.QUOTA_PRO_VOICE_SECONDS,
        "video": settings.QUOTA_PRO_VIDEOS,
    },
}


def _get_quota_key(user_id: str, resource: str) -> str:
    """Get Redis key for quota tracking"""
    month_key = datetime.utcnow().strftime("%Y-%m")
    return f"quota:{user_id}:{month_key}:{resource}"


async def check_and_consume_quota(
    user_id,
    resource: str,
    plan: str = "free",
    amount: int = 1
) -> bool:
    """
    Check if user has quota and consume it atomically
    
    Args:
        user_id: User ID
        resource: Resource type (image, voice, video)
        plan: User's plan
        amount: Amount to consume
    
    Returns:
        True if quota available and consumed
    """
    redis = await get_redis()
    
    plan_limits = QUOTA_LIMITS.get(plan, QUOTA_LIMITS["free"])
    limit = plan_limits.get(resource, 0)
    
    # Check for unlimited
    if limit == -1:
        # Still record usage for analytics
        key = _get_quota_key(str(user_id), resource)
        await redis.incrby(key, amount)
        # Set expiry to end of month
        now = datetime.utcnow()
        next_month = now.replace(day=28) + timedelta(days=4)
        next_month = next_month.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        await redis.expireat(key, int(next_month.timestamp()))
        return True
    
    key = _get_quota_key(str(user_id), resource)
    
    # Get current usage
    current_usage = int(await redis.get(key) or 0)
    
    if current_usage + amount > limit:
        return False
    
    # Increment usage
    new_usage = await redis.incrby(key, amount)
    
    # Set expiry to end of month if not already set
    ttl = await redis.ttl(key)
    if ttl == -1:
        now = datetime.utcnow()
        next_month = now.replace(day=28) + timedelta(days=4)
        next_month = next_month.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        await redis.expireat(key, int(next_month.timestamp()))
    
    return True


async def get_quota_usage(user_id, plan: str = "free") -> List[QuotaDetail]:
    """
    Get quota usage for all resources
    
    Args:
        user_id: User ID
        plan: User's plan
    
    Returns:
        List of quota details
    """
    redis = await get_redis()
    plan_limits = QUOTA_LIMITS.get(plan, QUOTA_LIMITS["free"])
    
    quotas = []
    for resource, limit in plan_limits.items():
        key = _get_quota_key(str(user_id), resource)
        used = int(await redis.get(key) or 0)
        
        unlimited = limit == -1
        remaining = float('inf') if unlimited else max(0, limit - used)
        
        quotas.append(QuotaDetail(
            resource=resource,
            used=used,
            limit=limit if not unlimited else -1,
            remaining=remaining if not unlimited else -1,
            unlimited=unlimited
        ))
    
    return quotas


async def get_remaining_quota(user_id, resource: str, plan: str = "free") -> int:
    """
    Get remaining quota for a specific resource
    
    Args:
        user_id: User ID
        resource: Resource type
        plan: User's plan
    
    Returns:
        Remaining quota (-1 for unlimited)
    """
    plan_limits = QUOTA_LIMITS.get(plan, QUOTA_LIMITS["free"])
    limit = plan_limits.get(resource, 0)
    
    if limit == -1:
        return -1
    
    redis = await get_redis()
    key = _get_quota_key(str(user_id), resource)
    used = int(await redis.get(key) or 0)
    
    return max(0, limit - used)
