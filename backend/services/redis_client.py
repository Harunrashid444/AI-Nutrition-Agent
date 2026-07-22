"""
Redis client — caching and pub/sub for live dashboard updates.
"""
import json
import redis.asyncio as aioredis
from backend.config import get_settings

settings = get_settings()
_pool: aioredis.Redis | None = None


def get_redis() -> aioredis.Redis:
    global _pool
    if _pool is None:
        _pool = aioredis.from_url(settings.REDIS_URL, decode_responses=True)
    return _pool


async def cache_set(key: str, value: dict, ttl: int = 300) -> None:
    r = get_redis()
    await r.setex(key, ttl, json.dumps(value))


async def cache_get(key: str) -> dict | None:
    r = get_redis()
    raw = await r.get(key)
    return json.loads(raw) if raw else None


async def cache_del(key: str) -> None:
    r = get_redis()
    await r.delete(key)


async def publish_dashboard_update(user_id: str, event: dict) -> None:
    """Publish a dashboard update event for live WebSocket push."""
    r = get_redis()
    await r.publish(f"dashboard:{user_id}", json.dumps(event))
