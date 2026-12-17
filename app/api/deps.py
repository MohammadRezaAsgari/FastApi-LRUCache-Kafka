from collections.abc import AsyncGenerator

from redis import asyncio as aioredis
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.db.session import AsyncSessionLocal
from app.services.cache import CacheService


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    async with AsyncSessionLocal() as session:
        try:
            yield session
        except Exception:
            await session.rollback()
            raise


async def get_cache() -> AsyncGenerator[CacheService, None]:
    redis = aioredis.from_url(settings.redis_url, decode_responses=True)
    try:
        yield CacheService(redis)
    finally:
        await redis.aclose()
