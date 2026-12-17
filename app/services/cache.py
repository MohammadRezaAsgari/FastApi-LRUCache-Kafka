from redis import asyncio as aioredis

from app.config import settings


class CacheService:
    """
    Redis-backed LRU cache for city lookups.

    Keeps at most `settings.redis_max_entries` keys using a Redis list, and
    expires every cached entry after `settings.cache_ttl_seconds`.
    """

    def __init__(self, redis: aioredis.Redis) -> None:
        self.redis = redis
        self._key_index = "cache:cities:index"

    def _key(self, city: str) -> str:
        return f"cache:cities:{city.casefold()}"

    async def get(self, city: str) -> str | None:
        return await self.redis.get(self._key(city))

    async def set(self, city: str, country_code: str) -> None:
        key = self._key(city)
        index = self._key_index

        current_keys = await self.redis.lrange(index, 0, -1)
        reordered = [key, *(item for item in current_keys if item != key)]
        stale_keys = reordered[settings.redis_max_entries :]

        pipe = self.redis.pipeline()
        pipe.set(key, country_code, ex=settings.cache_ttl_seconds)
        if stale_keys:
            pipe.delete(*stale_keys)
        pipe.lrem(index, 0, key)
        pipe.lpush(index, key)
        pipe.ltrim(index, 0, settings.redis_max_entries - 1)
        await pipe.execute()
