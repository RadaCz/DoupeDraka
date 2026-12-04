# Repository status — current truth

**Canonical snapshot:** read this file first; older sprint acceptance docs are historical unless they link here.

| Field | Value |
|-------|--------|
| **Primary branch** | **`main`** |
| **Git `main` tip (docs + app)** | `09ed283baf26ab03167b6493254f4fe5670a8132` — `docs: align project status with DM-2B` |
| **Application feature baseline (DM-2B)** | `c7c2e16b722827198d5dcadf7b6964506e7f3a1b` (`c7c2e16`) |
| **CI evidence** | App: [47348334479](https://github.com/RadaCz/DoupeDraka/actions/runs/47348334479) @ `c7c2e16` (6/6). Docs: [47351793759](https://github.com/RadaCz/DoupeDraka/actions/runs/47351793759) @ `09ed283` (6/6). |
| **Prior application commits (DM arc)** | `3b7eedf` DM-2A · `52239be` DM-1.1 · `01c70ee` DM-1 |
| **Alembic head (ship)** | **`v006`** — `events.resolution_json`; CI runs `alembic upgrade head` |
| **Billing Sprint 37.4** | **`billing_settlement`** flow **DEFERRED** (not in app tree) |
| **Railway deployment** | **EXISTS** (GitHub-connected). **Runtime commit SHA was not independently verified** in this maintainer audit — confirm in Railway dashboard or deploy logs. |
| **Self-hosted staging runbook** | [`STAGING_RUNBOOK_V1.md`](STAGING_RUNBOOK_V1.md) — optional Docker/HTTPS path; **not** a substitute for knowing whether Railway is current. |
| **Android / iOS Telegram WebView QA** | **NOT TESTED** (physical devices) |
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

## Verification layers (do not conflate)

| Layer | What it proves |
|-------|----------------|
| **GitHub Actions (6 jobs)** | Fast/slow pytest, Postgres subset, Docker Alembic, Vitest/build, Playwright in Chromium — see [`DEPLOYMENT.md`](DEPLOYMENT.md#continuous-integration-github-actions). |
| **Playwright E2E** | Browser Mini App + isolated SQLite API; synthetic Telegram `initData`; **not** real Telegram WebView behavior. |
| **Physical Telegram QA** | Android/iOS WebView, safe areas, launcher — separate checklist; **not** required to do everyday local engine/UI work. |
| **Railway runtime** | Hosted HTTPS + Postgres; confirm deploy SHA in ops tooling. |

## Beta defaults

- **Lite-first:** `LLM_PROVIDER=fallback` — no paid provider required for closed beta.
- Playwright / Vitest **≠** physical Telegram QA.

## Release gates (closed beta)

Closed beta still needs: confirmed production/Railway deploy health, physical Telegram WebView QA on target devices, and facilitator-led player playtest. **Local development on `main` is not blocked on device QA.**

## Deferred (do not ship mixed)

- Sprint **37.4 billing settlement** (`billing_settlement`, `test_sprint37_4_*`) — not in app tree

## Historical docs

Sprint acceptance reports under `docs/SPRINT_*` may still say **NOT DEPLOYED** for first-time staging — treat as **historical** unless they link here. Railway existence does not retroactively rewrite those snapshots.

## Next operator actions

1. Confirm Railway deploy SHA matches intended `main` commit (dashboard / deploy hook).
2. Physical WebView QA when validating Telegram UX ([`SPRINT_38_TELEGRAM_QA_PROTOCOL.md`](SPRINT_38_TELEGRAM_QA_PROTOCOL.md)).
3. Pilot playtest (3–5), then cohort 10–15.
4. Commit pending **repo hygiene** cleanup (untracked scratch removal) when approved.