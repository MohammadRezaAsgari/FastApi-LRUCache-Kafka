import json
from datetime import UTC, datetime

from aiokafka import AIOKafkaProducer

from app.config import settings


class KafkaLogProducer:
    """Produces JSON request-log messages to a Kafka topic."""

    def __init__(self) -> None:
        self._producer: AIOKafkaProducer | None = None
        self._enabled = settings.kafka_enabled

    async def start(self) -> None:
        if not self._enabled:
            return
        self._producer = AIOKafkaProducer(
            bootstrap_servers=settings.kafka_bootstrap_servers.split(","),
            value_serializer=lambda value: json.dumps(value).encode("utf-8"),
        )
        await self._producer.start()

    async def stop(self) -> None:
        if self._producer is not None:
            await self._producer.stop()
            self._producer = None

    async def log_request(
        self,
        *,
        city: str,
        response_time_ms: float,
        cache_hit: bool,
        hit_rate_percent: float,
    ) -> None:
        if self._producer is None:
            return
        message = {
            "timestamp": datetime.now(UTC).isoformat(),
            "city": city,
            "response_time_ms": round(response_time_ms, 2),
            "cache_hit": cache_hit,
            "cache_hit_rate_percent": round(hit_rate_percent, 2),
        }
        await self._producer.send_and_wait(settings.kafka_topic, message)
