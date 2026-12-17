import asyncio


class RequestStats:
    """In-process counters for cache hit rate since application start."""

    def __init__(self) -> None:
        self._total = 0
        self._hits = 0
        self._lock = asyncio.Lock()

    async def record(self, cache_hit: bool) -> float:
        async with self._lock:
            self._total += 1
            if cache_hit:
                self._hits += 1
            return self._hits / self._total * 100


request_stats = RequestStats()
