# Breathe ESG Prototype

Django REST + React app for ingesting SAP, utility, and travel data, normalizing to a canonical activity model, and letting analysts review and approve rows before audit lock.

## Quick start (local)

### Prerequisites
- Python 3.12+, [uv](https://docs.astral.sh/uv/)
- Node.js 20+
- Optional: Docker for PostgreSQL

### Backend

```bash
cd backend
uv sync
uv run python manage.py migrate
uv run python manage.py seed_demo --ingest-samples
uv run python manage.py runserver 0.0.0.0:8000
```

### Frontend (dev with hot reload)

```bash
cd frontend
npm install
npm run dev
```

Open http://localhost:5173 — API proxied to Django on :8000.

### Production-like (single server)

```bash
chmod +x scripts/build.sh
./scripts/build.sh
cd backend
uv run python manage.py runserver 0.0.0.0:8000
```

Open http://localhost:8000 — React SPA served by Django.

## Demo tenant

All API requests require header:

```
X-Tenant-ID: demo
```

Seed command creates tenant `demo`, emission factors, and ingests sample CSVs from `backend/seed_data/`.

## API endpoints

| Method | Path | Description |
|--------|------|-------------|
| GET | `/api/v1/stats/` | Dashboard counts |
| GET/POST | `/api/v1/ingestion/` | List / upload ingestion runs |
| GET | `/api/v1/raw-rows/?status=SUSPICIOUS` | Review queue |
| POST | `/api/v1/raw-rows/{id}/approve/` | Approve row |
| POST | `/api/v1/raw-rows/{id}/reject/` | Reject row |
| POST | `/api/v1/raw-rows/bulk_approve/` | Bulk approve |
| GET | `/api/v1/audit/` | Audit trail |

## Background processing

File ingestion runs in a **background thread** inside the Django process (no Celery, no Redis). Upload returns 202 immediately; parsing and normalization complete within seconds for typical files.

## Docker Compose (PostgreSQL only)

```bash
docker compose up -d db backend
export DATABASE_URL=postgres://dev:dev@localhost:5432/breatheesg
cd backend && uv run python manage.py migrate && uv run python manage.py seed_demo --ingest-samples
```

## Deploy to Fly.io

```bash
# Install flyctl: https://fly.io/docs/hands-on/install-flyctl/
fly auth login
fly launch --no-deploy   # from repo root (uses fly.toml)
fly postgres create --name breathe-esg-db --region bom
fly postgres attach breathe-esg-db
fly secrets set SECRET_KEY=$(python -c "import secrets; print(secrets.token_urlsafe(50))")
fly secrets set DEBUG=False ALLOWED_HOSTS=your-app.fly.dev
fly deploy
fly ssh console -C "uv run python manage.py migrate"
fly ssh console -C "uv run python manage.py seed_demo --ingest-samples"
```

Replace `your-app.fly.dev` with your actual Fly app hostname.

## Documentation

- [MODEL.md](./MODEL.md) — data model and design rationale
- [DECISIONS.md](./DECISIONS.md) — ambiguity resolutions
- [TRADEOFFS.md](./TRADEOFFS.md) — deliberate omissions
- [SOURCES.md](./SOURCES.md) — source research and sample data

## Project structure

```
breathe-esg/
├── backend/          Django apps (core, ingestion, normalization, emissions, audit)
├── frontend/         React + Vite SPA
├── backend/seed_data/ Sample CSV files
├── scripts/build.sh  Build frontend + collectstatic
├── Dockerfile        Multi-stage production build
└── fly.toml          Fly.io deployment config
```
