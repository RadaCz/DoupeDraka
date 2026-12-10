# Skill: Blast radius map

**Mandatory reference** for pre-action reflection and post-action verification. When paths change, name the jobs/gates from this map — do not guess from memory.

## GitHub CI jobs (`.github/workflows/ci.yml`)

| Job | Typical trigger paths |
|-----|------------------------|
| `backend` | `app/**`, `tests/test_*.py` (fast), `scripts/secret_scan.py`, `requirements*.txt` |
| `backend-postgres` | `app/**`, `alembic/**`, `tests/test_concurrency.py`, `tests/test_alembic*.py`, `tests/test_live_http_mini_app.py` (when `DOUPE_LIVE_HTTP=1`) — **`alembic upgrade` + `alembic check`** (model vs migration; not only pytest head assertions) |
| `backend-slow` | `tests/**` with `@pytest.mark.slow` |
| `docker-alembic` | `Dockerfile`, `alembic/**`, `localization/**` |
| `frontend` | `frontend/src/**`, `frontend/package.json`, `frontend/tsconfig*.json`, vitest tests |
| `frontend` → `typecheck:e2e` | `frontend/e2e/*.ts`, `frontend/e2e/e2e-harness-config.mjs`, `frontend/e2e/*.d.mts` |
| `e2e-deps` | `requirements-dev.txt`, `frontend/package-lock.json`, harness validate step |
| `e2e (*)` matrix | `frontend/e2e/**`, `app/**` (webServer), `reports/e2e-matrix-*.json` |

## E2E suites (matrix)

| Suite | Runner |
|-------|--------|
| `critical` | `npm run test:e2e -- --suite=critical` — chapter-journey phases |
| `journey-spine` … `journey-alt` | Six parallel shards — long Chapter One UI journeys (see `e2e-harness-config.mjs`) |
| `regression` | `--suite=regression` — combat-saves + coupling dedicated specs (no full Ch1 journeys) |
| `responsive` | layout / ac15 smoke |
| `visual` | adventure-visuals |
| `extended` | leftover e2e-smoke chunks |

Harness contract: `node e2e/validate-e2e-harness.mjs` (also inside `run-tests.mjs` unless `E2E_SKIP_HARNESS_VALIDATE=1`).

## Python gates (local + CI)

| Gate | Command |
|------|---------|
| Harness validation | `tests/test_e2e_harness_validation.py`, `node e2e/validate-e2e-harness.mjs` |
| Rate limits | `tests/test_api_rate_limits.py`, `tests/test_rate_limit_route_gate.py` |
| E2E runner timeouts | `tests/test_e2e_runner_phase_timeouts.py` |
| Backend surface (on commit) | `python tools/agent_gates.py clean-commit` → **`backend-surface`** when `alembic/versions/**`, `app/db.py`, or `app/api.py` is staged: unique Alembic `revision` ids, list tests importing `app.api` / `app.db`, monkeypatch mock signatures vs `app.api` |

### Alembic / billing blast radius (do not skip)

| Change | Also update / run |
|--------|-------------------|
| New `alembic/versions/vNNN_*.py` | `tests/test_alembic_v004.py` or successor **head** assertion; `backend-postgres` + `docker-alembic` **`alembic check`** |
| Rename revision id (`v006` → `v007`) | Grep `v006` in `tests/`; re-run backend-surface gate |
| `app/db.py` columns/indexes | Migration must match SQLAlchemy (`unique=` vs migration `unique=True`) |
| `app/api.py` `atomic_*_energy` / `reconcile_narrator_billing` | Tests with `monkeypatch.setattr("app.api.…")` must accept new keyword-only args |

## Silent-config failure patterns (watch every harness change)

| Symptom | Likely cause |
|---------|----------------|
| `Error: No tests found` (~10–30s phase) | Phase uses `--project=e2e-smoke` for a file in `PLAYWRIGHT_DEDICATED_SMOKE_IGNORE_GLOBS` — use `e2e-dedicated` / `dedicatedSpecPhase()` |
| Harness `0 errors` but CI red | Validator gap — extend `validate-e2e-harness.mjs` + pytest |
| `typecheck:e2e` TS7016 on `.mjs` | Missing `e2e-harness-config.d.mts` or readonly/mutable mismatch in `playwright.config.ts` |
| Regression dies in &lt;60s | Early phase fail or config load — not a timeout flake |

## Product gates (not CI)

Telegram WebView, Railway SHA, human playtest — parallel evidence; never substitute for CI on the pushed SHA.