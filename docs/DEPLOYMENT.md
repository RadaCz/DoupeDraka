# Local Development and Deployment

## Local API and frontend

Requirements: Python 3.12 and Node.js 24.24.0 (npm 11.21.3; see `.nvmrc` and `frontend/package.json`).

```powershell
cd DoupeDraka
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --require-hashes -r requirements-dev.lock
python -m uvicorn app.api:app --reload
```

In another PowerShell:

```powershell
cd DoupeDraka/frontend
npm ci
npm run dev
```

API docs: `http://127.0.0.1:8000/docs`; Vite: `http://127.0.0.1:5173`.
Opening Vite outside Telegram intentionally shows the authentication gate.

## Telegram Mini App development

1. Configure a real Telegram bot token in the private root `.env`; do not share or
   commit it.
2. Run the API and frontend as above.
3. Expose port 5173 with a temporary HTTPS tunnel such as `ngrok http 5173`.
4. Set `NGROK_HOST` in `frontend/.env` to the tunnel hostname only, then restart Vite.
5. Set the bot's Mini App menu button to the HTTPS URL and open it inside Telegram.

Only use a temporary tunnel for your own QA and stop it afterward. The browser E2E
suite uses synthetic signed `initData` and does not require Telegram or a real token.

## Database and containers

### SQLite (local default)

SQLite is the default development database (`sqlite+aiosqlite:///./data/dnd.db`).
`init_db()` still calls `create_all` for fast local bootstrap; prefer Alembic when sharing
schema with production.

### PostgreSQL (production)

Use asyncpg:

```env
DATABASE_URL=postgresql+asyncpg://doupe:doupe@localhost:5432/doupedraka
DB_POOL_SIZE=10
DB_MAX_OVERFLOW=20
DB_BOOTSTRAP=none
```

Set `DB_BOOTSTRAP=none` in production so startup does not run `create_all`; apply schema with Alembic only. Local SQLite dev keeps the default `create_all`.

Docker Compose includes Postgres 16 (persistent volume `pgdata`):

```powershell
Copy-Item .env.docker.example .env.docker
# Align POSTGRES_PASSWORD and DATABASE_URL in .env.docker
docker compose --env-file .env.docker up -d postgres
docker compose --env-file .env.docker run --rm api alembic upgrade head
docker compose --env-file .env.docker up -d api frontend bot
```

Migrations (clean database):

```powershell
alembic upgrade head
```

Revision chain head is **`v006`** (`v005` timestamps NOT NULL; `v006` adds `events.resolution_json`).

Set `PYTEST_DATABASE_URL` to the same URL when running concurrency tests against Postgres (as in CI).

Develop on **`main`** only. Deploy or tag releases from commits with green CI on `main`
(backend, docker-alembic, backend-postgres, backend-slow, frontend, e2e).

**Verified application baseline (2026-12-04):** `c7c2e16b722827198d5dcadf7b6964506e7f3a1b` on **`main`**
— CI run **[47348334479](https://github.com/RadaCz/DoupeDraka/actions/runs/47348334479)** **6/6 success** (DM-2B). Alembic head: **`v006`**
(journal `resolution_json`). **Billing Sprint 37.4 settlement** remains **deferred** in app code.

**Railway:** a GitHub-connected deployment is in use (single-service Dockerfile). The
**runtime commit SHA was not independently verified** in repository maintenance audits —
confirm in the Railway project. Do not confuse Railway with the optional self-hosted
Docker staging runbook below.

Canonical status: [`REPO_STATUS_CURRENT.md`](REPO_STATUS_CURRENT.md).

## Continuous integration (GitHub Actions)

On every push to `main`, **six parallel jobs** (see `.github/workflows/ci.yml`):

| Job | Purpose |
|-----|---------|
| `backend` | `secret_scan.py` + pytest **fast** layer (`-m "not slow"`) |
| `backend-slow` | pytest **slow** layer (`-m slow`) |
| `backend-postgres` | `alembic upgrade head` + selected Postgres integration tests |
| `docker-alembic` | Build production API image; `alembic upgrade head` + `alembic check` in container |
| `frontend` | Vitest, TypeScript checks, production build |
| `e2e` | `npm run test:e2e` — Playwright via `e2e/run-tests.mjs` (isolated SQLite API) |

These are **different checks**; all six must pass for a green CI run.

**Secret scan limits:** `scripts/secret_scan.py` scans **tracked** text files and skips
binary extensions plus `SKIP_DIRS` (including `frontend/e2e`) and `SKIP_FILES` (test
fixtures such as `frontend/e2e/telegram.ts`). It does **not** replace a full history
audit; see `scripts/audit_secret_hygiene.py` for path-only historical notes.

**E2E vs Telegram:** Playwright uses synthetic signed `initData` and a temporary database.
Screenshot specs may seed API state via fixtures — captured PNGs do **not** prove a human
played the same scenario on production engine data. Physical Telegram WebView QA is separate.

## Self-hosted staging deployment (Lite-first, optional)

Operational runbook: [`STAGING_RUNBOOK_V1.md`](STAGING_RUNBOOK_V1.md) (architecture, env,
migrations, backup/rollback, smoke tests).

**Compose stack:** root `docker-compose.yml` builds API (`Dockerfile`), production frontend
(`frontend/Dockerfile` + `frontend/nginx.conf` proxy `/api` → `api:8000`), Postgres 16 (`pgdata`
volume), and Telegram bot (`python -m app.bot`). Public staging merges
**`docker-compose.staging.yml`**: resets Postgres/API/bot ports, binds frontend **`127.0.0.1:5173:80`**
only (HTTPS terminates on host reverse proxy).

**First staging deploy order** (detail v [`STAGING_RUNBOOK_V1.md`](STAGING_RUNBOOK_V1.md) §4–§6):

1. Configure `.env.docker` on the server (never commit).
2. `python scripts/staging_preflight.py .env.docker --mode staging` → exit 0.
3. `docker compose … config` — requires **Compose v2.24+** (`ports: !reset` in staging overlay).
4. `up -d postgres` → wait healthy.
5. `run --rm api alembic upgrade head`.
6. `up -d api frontend bot` (+ HTTPS reverse proxy to `127.0.0.1:5173`).
7. Verify `/api/health` and `/api/ready` over HTTPS, then Telegram Mini App smoke.

```powershell
Copy-Item .env.docker.example .env.docker
# Edit on the server only — never commit.
python scripts/staging_preflight.py .env.docker --mode staging
docker compose --env-file .env.docker -f docker-compose.yml -f docker-compose.staging.yml config
docker compose --env-file .env.docker -f docker-compose.yml -f docker-compose.staging.yml up -d postgres
docker compose --env-file .env.docker -f docker-compose.yml -f docker-compose.staging.yml run --rm api alembic upgrade head
docker compose --env-file .env.docker -f docker-compose.yml -f docker-compose.staging.yml up -d api frontend bot
```

Until steps 1–7 pass on a real host, staging is **not verified for players** (repository
artifacts alone are insufficient).

Lite-first staging requires `DB_BOOTSTRAP=none`, `LLM_PROVIDER=fallback`,
`postgresql+asyncpg` `DATABASE_URL` aligned with `POSTGRES_*`, HTTPS `MINI_APP_URL`, and
matching `CORS_ORIGINS`. Local dev may use plain `docker-compose.yml` with published ports.

HTTPS terminates at an external reverse proxy (Caddy/nginx) in front of the frontend
container; do not expose `vite` dev server on staging.

## Continuous integration

GitHub Actions on push to **`main`** runs:

- backend: `python -m pytest -q`
- docker-alembic: `docker build` API image, then `alembic upgrade head` and `alembic check` on Postgres 16 inside the runtime container (same path as `docker compose run --rm api alembic …`)
- backend-postgres: `alembic upgrade head`, then `tests/test_concurrency.py` and `tests/test_alembic_v005.py`
- frontend: Vitest and `npm run build`
- e2e: `npm run test:e2e` (API on 8001, Vite on 5174); Chromium only

**Dependency caching (od `0112747`):**

- `setup-python` with `cache: pip` keyed on `requirements-dev.lock` (all Python jobs).
- `setup-node` with `cache: npm` on `frontend/package-lock.json` (frontend + e2e).
- `actions/cache` on `~/.cache/ms-playwright` keyed on `hashFiles('frontend/package-lock.json')`.
  Install step still runs `npx playwright install --with-deps chromium`; on cache hit downloads are skipped.

`docker compose up --build` is configured for the API, bot, and frontend. The API
runtime image ships `alembic.ini`, `alembic/`, and the `alembic` CLI (equivalent:
`python -m alembic`). Before the first run (and before upgrades), apply migrations
inside the API image:

```powershell
docker compose run --rm api alembic upgrade head
```

Set `MINI_APP_URL` to the public HTTPS origin of the frontend service so `/start` can
open the Mini App. API exposes `/health` for liveness and `/ready` after the database
answers `SELECT 1`.

## Narration provider

The default `LLM_PROVIDER=fallback` runs without a model. For local Ollama, set
`LLM_PROVIDER=ollama`, configure `OLLAMA_URL` and `OLLAMA_MODEL`, and start Ollama.
Narration failure falls back without blocking or undoing a committed turn.

Real payments are not enabled. Top-up routes remain admin-gated; do not configure a
production payment flow without a separate product/security review.

## Admin telemetry

Set `ADMIN_API_KEY` (alias: `ADMIN_TOKEN`) in the API `.env`. Pass it as the
`X-Admin-Token` header on admin routes.

```powershell
curl -s -H "X-Admin-Token: $env:ADMIN_API_KEY" http://127.0.0.1:8000/admin/stats
```

The response includes character counts, deaths per character, popular shop items,
and LLM fallback rates from the first-party `analytics_events` table (no third-party
analytics SDK).

## Seed script (QA / load smoke)

From the repo root with the same `DATABASE_URL` as the API:

```powershell
python scripts/seed_test_data.py
```

This creates user `qa_seed_player`, five leveled characters with varied inventories,
and fifty random engine turns plus journal rows. Use it to exercise the UI and DB
without manual play.

## Load testing

Start the API with optional mock narration (no external LLM calls):

```env
LOAD_TEST_ENABLED=true
ACTION_RATE_LIMIT=240/minute
AUTH_RATE_LIMIT=240/minute
```

```powershell
python scripts/load_test.py --base-url http://127.0.0.1:8000 --users 20 --turns 5 --mock-llm
```

The script reports engine vs narration latency percentiles and prints in-process
gateway hit counters from `GET /health`.

## Health check

`GET /health` returns version, uptime, database dialect/status, configured LLM providers,
and gateway metrics. `GET /ready` remains a minimal `SELECT 1` probe for orchestrators.

## Known deprecation warnings (documented, not yet refactored)

- FastAPI `@app.on_event("startup")` — migrate to lifespan handlers when touching `app/api.py` startup.
- `datetime.utcnow()` in `app/api.py` — replace with timezone-aware `datetime.now(datetime.UTC)` in a focused pass.
