# Database (local infrastructure)

Docker Compose stack for local development: **PostgreSQL 18 with pgvector**, **pgAdmin**, **MinIO**, **Redis**, and **RedisInsight**. Additional services (Qdrant, Neo4j, Postgres MCP) are defined but commented out—uncomment them in `docker-compose-pgvector-latest.yml` when needed.

## Prerequisites

- [Docker Desktop](https://www.docker.com/products/docker-desktop/) (or Docker Engine + Compose v2)
- Ports available on the host (defaults below)

## Quick start

```bash
cd database
cp .env.sample .env.local
docker compose --env-file .env.local -f docker-compose-pgvector-latest.yml up -d
```

Verify Postgres is healthy:

```bash
docker compose --env-file .env.local -f docker-compose-pgvector-latest.yml ps
```

## Configuration

Copy `.env.sample` to `.env.local` and adjust values. **Do not commit `.env.local`** (it is gitignored).

| Variable | Default | Description |
|----------|---------|-------------|
| `POSTGRES_USER` | `admin` | Database superuser |
| `POSTGRES_PASSWORD` | `odoo_db_dev_password` | Database password |
| `POSTGRES_DB` | `odoo_db` | Database name |
| `POSTGRES_PORT` | `5432` | Host port for Postgres |
| `PGADMIN_DEFAULT_EMAIL` | `admin@admin.com` | pgAdmin login email |
| `PGADMIN_DEFAULT_PASSWORD` | `admin` | pgAdmin login password |
| `PGADMIN_PORT` | `5050` | Host port for pgAdmin |
| `MINIO_ROOT_USER` | `minioadmin` | MinIO root access key |
| `MINIO_ROOT_PASSWORD` | `minioadmin` | MinIO root secret key |
| `MINIO_API_PORT` | `9000` | Host port for MinIO S3 API |
| `MINIO_CONSOLE_PORT` | `9001` | Host port for MinIO console |
| `REDIS_PORT` | `6379` | Host port for Redis |
| `REDISINSIGHT_PORT` | `5540` | Host port for RedisInsight |

Optional-service variables (`QDRANT_*`, `NEO4J_*`, etc.) are documented in `.env.sample` for when you enable those services in the compose file.

## Services

### PostgreSQL (pgvector)

- **Image:** `pgvector/pgvector:pg18`
- **URL (from host):** `postgresql://admin:odoo_db_dev_password@127.0.0.1:5432/odoo_db` (prefer `127.0.0.1` over `localhost` on Windows to avoid IPv6 connect hangs)
- **URL (from other containers):** `postgresql://admin:odoo_db_dev_password@postgres:5432/odoo_db`

Data is stored in the `postgres_data` Docker volume.

### pgAdmin

- **URL:** http://localhost:5050
- **Login:** values from `PGADMIN_DEFAULT_EMAIL` / `PGADMIN_DEFAULT_PASSWORD`
- The Postgres server is pre-registered on startup via `servers.json.template` (credentials injected from `.env.local`).

### MinIO

- **API:** http://localhost:9000
- **Console:** http://localhost:9001
- **Login:** `MINIO_ROOT_USER` / `MINIO_ROOT_PASSWORD` (defaults `minioadmin` / `minioadmin`)
- **From other containers:** endpoint `http://minio:9000`

### Redis

- **URL (from host):** `redis://127.0.0.1:6379`
- **URL (from other containers):** `redis://redis:6379`
- AOF persistence enabled (`appendonly yes`); data in the `redis_data` volume.

### RedisInsight

- **URL:** http://localhost:5540
- Add a database with host `redis`, port `6379` (no password by default).

### Optional services (disabled by default)

Uncomment the relevant blocks in `docker-compose-pgvector-latest.yml`, then recreate the stack:

| Service | Default port | Notes |
|---------|--------------|-------|
| Postgres MCP | `8000` | SSE at `http://localhost:8000/sse` |
| Qdrant | `6333` | Vector store |
| Neo4j | `7474` (HTTP), `7687` (Bolt) | Graph database |

Align `backend/.env.local` with any services you enable—see `backend/.env.sample` for connection strings.

## Backend integration

After Postgres is running, point the FastAPI backend at the same credentials:

```bash
# backend/.env.local
DATABASE_URL=postgresql+psycopg://admin:odoo_db_dev_password@127.0.0.1:5432/odoo_db
```

Then apply migrations from `backend/`:

```bash
cd backend
uv run alembic upgrade head
```

## Common commands

Start (detached):

```bash
docker compose --env-file .env.local -f docker-compose-pgvector-latest.yml up -d
```

Stop (keep data):

```bash
docker compose --env-file .env.local -f docker-compose-pgvector-latest.yml down
```

Stop and **delete all volumes** (full reset):

```bash
docker compose --env-file .env.local -f docker-compose-pgvector-latest.yml down -v
```

View logs:

```bash
docker compose --env-file .env.local -f docker-compose-pgvector-latest.yml logs -f postgres
```

Connect with `psql` inside the container:

```bash
docker compose --env-file .env.local -f docker-compose-pgvector-latest.yml exec postgres \
  psql -U admin -d odoo_db
```

## Files

| File | Purpose |
|------|---------|
| `docker-compose-pgvector-latest.yml` | Compose stack definition |
| `.env.sample` | Environment template (copy to `.env.local`) |
| `servers.json.template` | pgAdmin server preset (templated at container start) |

## Troubleshooting

**Port already in use** — Change `POSTGRES_PORT` or `PGADMIN_PORT` in `.env.local` and update `DATABASE_URL` in `backend/.env.local` to match.

**Backend cannot connect** — Ensure the stack is up (`docker compose … ps`), credentials match between `database/.env.local` and `backend/.env.local`, and you use `localhost` from the host (not `postgres`).

**Fresh database** — Run `down -v` to remove volumes, then `up -d` again. Re-run `uv run alembic upgrade head` in `backend/`.

**pgAdmin shows no server** — Restart the pgAdmin container after changing Postgres credentials in `.env.local`; the server entry is generated from `servers.json.template` on start.


# optional 
docker compose --env-file .env.local -f docker-compose-pgvector-latest.yml up -d

docker compose --env-file .env.local -f docker-compose-pgvector-latest.yml down -v 