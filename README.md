# Country City Codes

FastAPI service for storing and retrieving city country codes, backed by PostgreSQL, Redis LRU caching, and Kafka request logging.

## Structure

```text
app/
  api/
    routes/           # health and cities routers
    deps.py           # FastAPI dependencies
  db/                 # SQLAlchemy engine, session, base
  models/             # ORM models
  schemas/            # Pydantic request/response models
  services/           # Redis cache, Kafka producer, city logic, stats
  config.py           # pydantic-settings configuration
  main.py             # app + lifespan
scripts/
  ingest_cities.py    # CSV ingestion through the API
docker/
  Dockerfile          # single-stage image
  start.sh            # container entrypoint (uvicorn)
docker-compose.yml
requirements.txt
.env
```

## Getting started

```powershell
docker compose up --build
```

- Health check: `http://localhost:8000/api/v1/health`
- Swagger: `http://localhost:8000/docs`
- Kafka UI: `http://localhost:8081`
- Adminer: `http://localhost:8082` (PostgreSQL, server `postgres`, credentials from `.env`)
- Ingest data: `python -m scripts.ingest_cities`

The Kafka topic is created automatically on the first log message. You can also create it manually in Kafka UI.

## API

### Upsert city

```http
POST /api/v1/cities
Content-Type: application/json

{
  "city": "Tehran",
  "country_code": "IR"
}
```

Creates the city if it does not exist, otherwise updates its country code. The cache is refreshed after the write.

### Get country code

```http
GET /api/v1/cities/Tehran
```

Checks Redis first, then PostgreSQL. Every request logs response time, cache hit/miss, and cache hit rate to the Kafka topic defined by `KAFKA_TOPIC`.

The API service creates its tables on startup. For production, replace `init_db()` with Alembic migrations.
