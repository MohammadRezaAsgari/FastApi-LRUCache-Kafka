from collections.abc import AsyncGenerator

from redis import asyncio as aioredis

from app.config import settings
from app.db.session import get_db
from app.services.cache import CacheService
from app.services.kafka_producer import KafkaLogProducer, kafka_producer
from app.services.request_stats import RequestStats, request_stats

__all__ = ["get_cache", "get_db", "get_kafka", "get_stats"]


async def get_cache() -> AsyncGenerator[CacheService, None]:
    redis = aioredis.from_url(settings.redis_url, decode_responses=True)
    try:
        yield CacheService(redis)
    finally:
        await redis.aclose()


def get_kafka() -> KafkaLogProducer:
    return kafka_producer


def get_stats() -> RequestStats:
    return request_stats
