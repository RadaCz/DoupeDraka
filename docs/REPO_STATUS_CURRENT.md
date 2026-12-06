# Repository status — current truth

**Canonical snapshot:** read this file first for HEAD, CI, and milestone status. Other docs should link here instead of competing. Older sprint acceptance docs are **historical** unless they link here.

**Nightly autonomous development:** rules in [`../AGENTS.md`](../AGENTS.md); live handoff in [`NIGHTLY_DEVELOPMENT_STATE.md`](NIGHTLY_DEVELOPMENT_STATE.md) + [`NIGHTLY_DEVELOPMENT_BACKLOG.md`](NIGHTLY_DEVELOPMENT_BACKLOG.md). Agent work branch: `agent/nightly-development` (never auto-merge to `main`).

| Field | Value |
|-------|--------|
| **Primary branch** | **`main`** (stable). Agent work: **`agent/nightly-development`**. |
| **Git `main` HEAD** | `48bfe37` — **PR #49 merge**: Alpha 1.0 Chapter One Mini App (Stages A–C) |
| **Merge-commit CI** | [#47641720403](https://github.com/RadaCz/DoupeDraka/actions/runs/47641720403) @ `48bfe37` — **GREEN** all 10 jobs (verified on merge SHA, not only prior PR tip) |
| **Nightly tip** | Follow `NIGHTLY_DEVELOPMENT_STATE.md` — Closed Alpha **RC** phase (UX polish + playtest readiness; no new rooms/systems) |
| **Alpha contract** | Mini App create → Cellar → decisions/combat → Ch1 locations → reload → Bell Warden → Caldus ending; Playwright ≠ WebView |
| **Alembic head (ship)** | **`v006`** — `events.resolution_json`; CI runs `alembic upgrade head` |
| **Billing Sprint 37.4** | **`billing_settlement`** flow **DEFERRED** (not in app tree) |
| **Railway deployment** | **EXISTS** (GitHub-connected). **Runtime commit SHA NOT VERIFIED** — do not assume it equals `48bfe37`. |
| **Android / iOS Telegram WebView QA** | **NOT TESTED** (physical devices) — smoke checklist in `CLOSED_ALPHA_PLAYTEST_NOTES.md` / `TELEGRAM_PHONE_QA.md` |
| **Player playtest** | **RC READY (CONDITIONAL)** — automated Mini App green on merge; human WebView + Railway SHA still open |
| **Normal provider / billing smoke** | **NOT TESTED** on production-like hosting |

## Branch policy

- **`main`** = stable baseline and intended Railway deploy source (confirm in Railway dashboard).
- **`agent/nightly-development`** = autonomous nightly commits only; draft PR for human merge; never auto-merge.
- Do not use `clean-main` (remote removed).

## Shipped on `main` (recent product)

| Concern | Commit | Status |
|---------|--------|--------|
| **Alpha 1.0 Chapter One Mini App (Stages A–C)** | `48bfe37` (merge) | **ON MAIN** — merge CI green |
| Action Outcome + rejected visibility + chip priority + complete-ui | included via merge | **ON MAIN** |
| Persistent Adventure Scene Context (Play) | included via merge | **ON MAIN** |
| Open Intent Cellar→River (coverage **STOPPED**) | included via merge | **ON MAIN** |
| Fantasy Play / Combat / Character chrome | included via merge | **ON MAIN** |
| Mid-adventure reload → continue via UI | included via merge | **ON MAIN** |

## Open Intent M1.3 (Intent Quality & Czech Narration) — shipped

Roadmap: [`OPEN_INTENT_GAMEPLAY_ROADMAP.md`](OPEN_INTENT_GAMEPLAY_ROADMAP.md). **Phase 2 Bandit Camp** (#322) and **Phase 3 Mara NPC** (#326, including composer UI playpass) shipped on nightly — see `NIGHTLY_DEVELOPMENT_STATE.md`.

| Concern | Status |
|---------|--------|
| Czech listen/force without panel/deska wording | **PASS** (on main) |
| Crack observation → listen-or-peek clarification | **PASS** |
| Lite skill-check narration no EN+CS splice | **PASS** |
| Playwright Mini App UI playpass (composer) | **PASS** — `docs/pr-screenshots/open-intent-m13/` |
| CI #318 @ `d660330` | **GREEN** |
| Telegram WebView | **NOT VERIFIED** |

**Boundaries (unchanged):** engine owns mechanics; ScenePackage read-only; Lite offline; Normal propose-only + existing billing; **no** second action engine.

## Adventure Director (product truth)

| Milestone | Status |
|-----------|--------|
| **DM-1 → DM-2B** | **IMPLEMENTED** on `main` |
| **DM-3 — Structured Campaign Memory** | **IMPLEMENTED** |
| **DM-4.1 / DM-4.2 / DM-4.3** | **IMPLEMENTED** |
| **Integrated Gameplay Contract** | **ON MAIN** (`9248f5f`+) |
| **Persistent Scene Context UI** | **ON MAIN** (`39bde6b`) |
| **Open Intent — Cellar vertical slice** | **ON MAIN** through M1.3 |
| **GEN-1 — Seed-based generation** | **NOT IMPLEMENTED** |

## Verification layers (do not conflate)

| Layer | Status |
|-------|--------|
| **GitHub Actions on `39bde6b`** | E2E **FAILED** (#312) — not green |
| **Local Open Intent pytest** | `tests/test_open_intent_cellar.py` + related DM tests — **PASS** |
| **Local frontend typecheck / build / Scene Context Vitest** | **PASS** |
| **Playwright ≠ physical Telegram WebView** | Chromium Mini App only |
| **Physical Telegram WebView** | **NOT VERIFIED** |
| **Real player pilot** | **NOT VERIFIED** |
| **Normal provider / billing smoke** | **NOT VERIFIED** |
| **Railway runtime SHA** | **NOT VERIFIED** from CI |

## Confirmed code-level gaps (still open)

1. **Darkvision:** data contract exists; no complete lighting exploration mechanic.
2. **GEN-1:** no `CampaignBlueprint` in `app/`.
3. **Nightly product order:** (1) Combat↔exploration **DONE** (#329) (2) NPC/cross-location continuity (Bandit playable aftermath shipping) (3) location Open Intent (4) fantasy visual system — **P2-0 plan + first Play slice shipping** (`design/FANTASY_PLAY_VISUAL_SYSTEM.md`, screenshots `play-fantasy-visual/`) (5) Alpha 1.0 (6) closed alpha → Normal monetization. Mara Phase 3 + Mara→river + mercy dialogue echo **DONE** on nightly.
4. **Duplicate travel chips** in some ScenePackage chip sets — pre-existing; not a Scene Context regression.
5. **Railway runtime SHA** and physical Telegram WebView — **NOT VERIFIED**.

## Beta defaults

- **Lite-first:** `LLM_PROVIDER=fallback` — no paid provider required for closed beta.
- Playwright / Vitest **≠** physical Telegram QA.

## Release gates (closed beta)

Closed beta still needs: green CI on current tip (including Scene Context + Open Intent when pushed), confirmed Railway deploy health, physical Telegram WebView QA, facilitator-led player playtest.

## Deferred (do not ship mixed)

- Sprint **37.4 billing settlement** (`billing_settlement`, `test_sprint37_4_*`) — not in app tree

## Historical docs

Sprint acceptance reports under `docs/SPRINT_*`, older AE audits, and stale HEAD claims in other markdown files are **historical**. Prefer this file + [`ALPHA_1_DEVELOPMENT_LEDGER.md`](ALPHA_1_DEVELOPMENT_LEDGER.md).

## Next operator actions

1. Confirm Railway runtime SHA matches **`main` `48bfe37`** (or later intentional main tip) before invites.
2. Run Android + iOS Telegram WebView smoke from [`CLOSED_ALPHA_PLAYTEST_NOTES.md`](CLOSED_ALPHA_PLAYTEST_NOTES.md) / [`TELEGRAM_PHONE_QA.md`](TELEGRAM_PHONE_QA.md).
3. Follow nightly RC tip CI in [`NIGHTLY_DEVELOPMENT_STATE.md`](NIGHTLY_DEVELOPMENT_STATE.md) — no auto-merge to `main`.
4. Do **not** start GEN-1 / new rooms / Open Intent expansion until authorized.

## Product direction — canonical nightly order

See [`NIGHTLY_DEVELOPMENT_BACKLOG.md`](NIGHTLY_DEVELOPMENT_BACKLOG.md) / [`NIGHTLY_AGENT_PROMPT.md`](NIGHTLY_AGENT_PROMPT.md). Open Intent remains the agency path ([`OPEN_INTENT_GAMEPLAY_ROADMAP.md`](OPEN_INTENT_GAMEPLAY_ROADMAP.md)): ScenePackage → StructuredActionProposal → validator → engine resolver; **no** parallel action engine. Visual rebuild follows critical continuity — plan then vertical slices from `design/visual-reference/play-screen-fantasy-target.jpg`.
