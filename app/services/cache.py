from redis import asyncio as aioredis

from app.config import settings


GET_SCRIPT = """
local value = redis.call('GET', KEYS[1])

if value then
    redis.call('LREM', KEYS[2], 0, KEYS[1])
    redis.call('LPUSH', KEYS[2], KEYS[1])
else
    -- Remove expired or missing keys from the index.
    redis.call('LREM', KEYS[2], 0, KEYS[1])
end

return value
"""


SET_SCRIPT = """
local cache_key = KEYS[1]
local index_key = KEYS[2]

local value = ARGV[1]
local ttl = tonumber(ARGV[2])
local max_entries = tonumber(ARGV[3])

-- 1. Store the cache entry with expiration.
redis.call('SET', cache_key, value, 'EX', ttl)

-- 2. Remove existing occurrences from the index.
redis.call('LREM', index_key, 0, cache_key)

-- 3. Mark this key as most recently used.
redis.call('LPUSH', index_key, cache_key)

-- 4. Find keys exceeding the maximum capacity.
local stale_keys = redis.call(
    'LRANGE',
    index_key,
    max_entries,
    -1
)

-- 5. Delete stale cache entries.
for _, stale_key in ipairs(stale_keys) do
    redis.call('DEL', stale_key)
end

-- 6. Keep only the most recently used keys.
redis.call('LTRIM', index_key, 0, max_entries - 1)

return #stale_keys
"""


class CacheService:
    """
    Redis-backed LRU cache for city lookups.

    Keeps at most `settings.redis_max_entries` keys using a Redis list,
    and expires every cached entry after `settings.cache_ttl_seconds`.

    All cache operations are executed atomically using Lua scripts.
    """

    def __init__(self, redis: aioredis.Redis) -> None:
        self.redis = redis
        self._key_index = "cache:cities:index"

        self._get_script = redis.register_script(GET_SCRIPT)
        self._set_script = redis.register_script(SET_SCRIPT)

    def _key(self, city: str) -> str:
        return f"cache:cities:{city.casefold()}"

    async def get(self, city: str) -> str | None:
        return await self._get_script(
            keys=[
                self._key(city),
                self._key_index,
            ],
        )

    async def set(self, city: str, country_code: str) -> None:
        await self._set_script(
            keys=[
                self._key(city),
                self._key_index,
            ],
            args=[
                country_code,
                settings.cache_ttl_seconds,
                settings.redis_max_entries,
            ],
        )
