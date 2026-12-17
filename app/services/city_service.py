from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import City
from app.services.cache import CacheService


def normalize_city(city: str) -> str:
    return city.strip().casefold()


def normalize_country_code(country_code: str) -> str:
    return country_code.strip().upper()


async def upsert_city(
    db: AsyncSession,
    cache: CacheService,
    city: str,
    country_code: str,
) -> None:
    """Insert a city or update its country code, then refresh the cache."""
    statement = insert(City).values(name=city, country_code=country_code)
    statement = statement.on_conflict_do_update(
        index_elements=[City.name],
        set_={"country_code": country_code},
    )
    await db.execute(statement)
    await db.commit()
    await cache.set(city, country_code)


async def lookup_city(
    db: AsyncSession,
    cache: CacheService,
    city: str,
) -> tuple[str | None, bool]:
    """Return (country_code, cache_hit) for a city."""
    cached = await cache.get(city)
    if cached is not None:
        # Refresh TTL and move the key to the front of the LRU list.
        await cache.set(city, cached)
        return cached, True

    result = await db.execute(
        select(City.country_code).where(City.name == city)
    )
    country_code = result.scalar_one_or_none()
    if country_code is None:
        return None, False

    await cache.set(city, country_code)
    return country_code, False
