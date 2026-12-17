# ruff: noqa: B008
from time import perf_counter

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_cache, get_db, get_kafka, get_stats
from app.schemas.city import CityIn, CityOut
from app.services.cache import CacheService
from app.services.city_service import (
    lookup_city,
    normalize_city,
    normalize_country_code,
    upsert_city,
)
from app.services.kafka_producer import KafkaLogProducer
from app.services.request_stats import RequestStats

router = APIRouter(prefix="/cities", tags=["cities"])


@router.post("", response_model=CityOut)
async def upsert_city_endpoint(
    payload: CityIn,
    db: AsyncSession = Depends(get_db),
    cache: CacheService = Depends(get_cache),
) -> CityOut:
    city = normalize_city(payload.city)
    country_code = normalize_country_code(payload.country_code)
    await upsert_city(db, cache, city, country_code)
    return CityOut(city=city, country_code=country_code)


@router.get("/{city}", response_model=CityOut)
async def get_city_endpoint(
    city: str,
    db: AsyncSession = Depends(get_db),
    cache: CacheService = Depends(get_cache),
    kafka: KafkaLogProducer = Depends(get_kafka),
    stats: RequestStats = Depends(get_stats),
) -> CityOut:
    started_at = perf_counter()
    normalized_city = normalize_city(city)

    country_code, cache_hit = await lookup_city(db, cache, normalized_city)
    response_time_ms = (perf_counter() - started_at) * 1000
    hit_rate_percent = await stats.record(cache_hit)

    await kafka.log_request(
        city=normalized_city,
        response_time_ms=response_time_ms,
        cache_hit=cache_hit,
        hit_rate_percent=hit_rate_percent,
    )

    if country_code is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"City '{normalized_city}' not found",
        )

    return CityOut(city=normalized_city, country_code=country_code)
