# Repository status — current truth

**Canonical snapshot:** read this file first; older sprint acceptance docs are historical unless they link here.

| Field | Value |
|-------|--------|
| **Primary branch** | **`main`** |
| **Application HEAD (`main` / `origin/main`)** | `c7c2e16b722827198d5dcadf7b6964506e7f3a1b` (`c7c2e16`) — `feat(dm-2b): make first-session NPCs state-aware` |
| **CI evidence for HEAD** | GitHub Actions run **[47348334479](https://github.com/RadaCz/DoupeDraka/actions/runs/47348334479)** @ `c7c2e16` — **6/6 SUCCESS** (`docker-alembic`, `backend`, `backend-postgres`, `backend-slow`, `frontend`, `e2e`) |
| **Prior application commits (DM arc)** | `3b7eedf` DM-2A cellar panel · `52239be` DM-1.1 narrative turns · `01c70ee` DM-1 ScenePackage NL |
| **Alembic head (ship)** | **`v006`** — `events.resolution_json` (`v006_event_resolution_json.py`; CI runs `alembic upgrade head`) |
| **Billing Sprint 37.4** | **`billing_settlement`** flow **DEFERRED** (not in app tree on `c7c2e16`) |
| **Staging HTTPS** | **NOT DEPLOYED** |
| **Android / iOS Telegram QA** | **NOT TESTED** |
| **Player playtest** | **NOT TESTED** |

## Branch policy

- **`main` is the only active development branch.**
- Do not use `clean-main` (remote removed).

## Adventure Director (product truth)

| Milestone | Status on `c7c2e16` |
|-----------|---------------------|
| **DM-1** | ScenePackage + scene-aware NL actions (Chapter One) — **shipped** (`01c70ee`) |
| **DM-1.1** | Free-form narrative turns; engine-first mechanical resolution — **shipped** (`52239be`) |
| **DM-2A** | Persistent Whispering Cellar stone panel puzzle — **shipped** (`3b7eedf`) |
| **DM-2B** | Living first session: Mara talk, contextual Caldus/Nib, NPC presence + description facts — **shipped** (`c7c2e16`) |
| **DM-3 — Campaign Memory** | Structured campaign memory beyond journal/LTM — **NOT IMPLEMENTED** |
| **GEN-1 — Seed-based generation** | Persistent `CampaignBlueprint` / procedural adventures — **NOT IMPLEMENTED** |

**Boundaries (unchanged):** engine owns mechanics and persisted state; ScenePackage is read-only context; Lite interpreter stays offline; Normal uses configured provider + existing billing contract. This is **not** a fully autonomous AI Dungeon Master.

## Beta defaults

- **Lite-first:** `LLM_PROVIDER=fallback` — no paid provider required for closed beta.
- Playwright / Vitest **≠** physical Telegram QA.

## Release gates

Closed beta blocked by: staging deploy on real HTTPS, physical Telegram QA, real-player playtest.

## Deferred (do not ship mixed)

- Sprint **37.4 billing settlement** (`billing_settlement`, `test_sprint37_4_*`) — not in app tree
- Tracked workspace scratch still in git index (see hygiene audit) — remove via separate commit after approval

## Next operator actions

1. Staging deploy per [`STAGING_RUNBOOK_V1.md`](STAGING_RUNBOOK_V1.md) — checkout **`c7c2e16`** (or newer app SHA with green CI), merge compose overlay, Alembic **`head`** (`v006`).
2. Physical QA on Android/iOS against staging HTTPS ([`SPRINT_38_TELEGRAM_QA_PROTOCOL.md`](SPRINT_38_TELEGRAM_QA_PROTOCOL.md)).
3. Pilot playtest (3–5), then cohort 10–15.
4. Repo hygiene: untrack diagnostic logs / SQLite WAL artifacts (`.gitignore` already lists them; index cleanup pending).