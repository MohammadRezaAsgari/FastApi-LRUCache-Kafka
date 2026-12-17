# Country City Codes

FastAPI service for storing and retrieving city country codes, backed by PostgreSQL, Redis LRU caching, and Kafka request logging.

## Structure

```text
app/
  api/
    routes/       # API routers (health, cities later)
    deps.py       # FastAPI dependencies
  db/             # SQLAlchemy engine, session, base
  models/         # ORM models
  schemas/        # Pydantic request/response models
  services/       # Redis cache and Kafka producer wrappers
  config.py       # pydantic-settings configuration
  main.py         # app factory + lifespan
docker/
  Dockerfile      # single-stage image
  start.sh        # container entrypoint (uvicorn)
docker-compose.yml
requirements.txt
.env
```

## Getting started

```powershell
docker compose up --build
```

Health check: `http://localhost:8000/api/v1/health`.

The API service creates its tables on startup. For production, replace `init_db()` with Alembic migrations.
