# Repository status — current truth

**Canonical snapshot:** read this file first for HEAD, CI, and milestone status. Other docs should link here instead of competing. Older sprint acceptance docs are **historical** unless they link here. Living vs archival map + **mandatory UI screenshot gates:** [`DOC_TRUTH_MAP.md`](DOC_TRUTH_MAP.md). Chronology spine (not a backlog): [`HISTORY_INDEX.md`](HISTORY_INDEX.md).

**Nightly autonomous development:** rules in [`../AGENTS.md`](../AGENTS.md); live handoff in [`NIGHTLY_DEVELOPMENT_STATE.md`](NIGHTLY_DEVELOPMENT_STATE.md) + [`NIGHTLY_DEVELOPMENT_BACKLOG.md`](NIGHTLY_DEVELOPMENT_BACKLOG.md). Agent work branch: `agent/nightly-development` (never auto-merge to `main`).

| Field | Value |
|-------|--------|
| **Primary branch** | **`main`** (stable). Agent work: **`agent/nightly-development`**. |
| **Git `main` HEAD** | `ba247ab` — **PR #52 merge**: Play world-stage Hra composition + E2E migration |
| **Merge-commit CI** | [#47679217900](https://github.com/RadaCz/DoupeDraka/actions/runs/47679217900) — **GREEN** (main @ `ba247ab`) |
| **Nightly tip** | pending push on `agent/nightly-development` — quick-generate cantrip 422 fix after `e70e534`; **await CI**. See [`NIGHTLY_DEVELOPMENT_STATE.md`](NIGHTLY_DEVELOPMENT_STATE.md). |
| **Alpha contract** | Mini App create → Cellar → decisions/combat → Ch1 locations → reload → Bell Warden → Caldus ending; Playwright ≠ WebView |
| **Alembic head (ship)** | **`v006`** — `events.resolution_json`; CI runs `alembic upgrade head` |
| **Billing Sprint 37.4** | **`billing_settlement`** flow **DEFERRED** (not in app tree) |
| **Railway deployment** | **EXISTS** (GitHub-connected). **Runtime commit SHA NOT VERIFIED** — do not assume it equals `ba247ab`. |
| **Android / iOS Telegram WebView QA** | **NOT TESTED** (physical devices) — smoke checklist in `CLOSED_ALPHA_PLAYTEST_NOTES.md` / `TELEGRAM_PHONE_QA.md` |
| **Player playtest** | **CONDITIONAL** — merge CI green; invites still need WebView + Railway SHA |
| **Normal provider / billing smoke** | **NOT TESTED** on production-like hosting |

## Branch policy

- **`main`** = stable baseline and intended Railway deploy source (confirm in Railway dashboard).
- **`agent/nightly-development`** = autonomous nightly commits only; draft PR for human merge; never auto-merge.
- Do not use `clean-main` (remote removed).

## Shipped on `main` (recent product)

| Concern | Commit | Status |
|---------|--------|--------|
| **Alpha 1.0 Chapter One Mini App (Stages A–C)** | `48bfe37` (PR #49) → RC `b3ba284` (PR #50) → Experience #1 `b1f8fe8` (PR #51) | **ON MAIN** — merge CI **GREEN** |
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
| **`main` merge CI @ `b1f8fe8`** | **GREEN** — [#47667995702](https://github.com/RadaCz/DoupeDraka/actions/runs/47667995702) (10/10) |
| **Pre-merge tip CI @ `5be9a50`** | **GREEN** 10/10 (push + PR) — merge-only flake/blocker on rest stream after Bell Warden defeat |
| **Nightly tip CI** | **Await** cantrip quick-generate fix; `4c4b341` extended e2e failed on `Choose exactly 3 cantrips` (wizard/cleric RNG) |
| **Playwright ≠ physical Telegram WebView** | Chromium Mini App only |
| **Physical Telegram WebView** | **NOT VERIFIED** |
| **Real player pilot / closed invites** | **BLOCKED** until WebView + Railway SHA |
| **Normal provider / billing smoke** | **NOT VERIFIED** |
| **Railway runtime SHA** | **NOT VERIFIED** from CI |
| **UI screenshot gates** | Agents must **open** `docs/product-reality-check-screenshots/` + relevant `docs/pr-screenshots/**` on UI changes ([`DOC_TRUTH_MAP.md`](DOC_TRUTH_MAP.md)) |

## Confirmed code-level gaps (still open)

1. **Darkvision:** data contract exists; no complete lighting exploration mechanic.
2. **GEN-1:** no `CampaignBlueprint` in `app/`.
3. **Nightly product order (canonical):** **Coding agents** — playability mandate #1–5 in [`NIGHTLY_DEVELOPMENT_STATE.md`](NIGHTLY_DEVELOPMENT_STATE.md). **Humans before invites** — WebView + Railway SHA (does not block coding). **Freeze** — rooms/OI/GEN-1/parallel engines only. Open Intent rooms / Stage A–C journey **DONE — STOP**. Detail: [`NIGHTLY_DEVELOPMENT_BACKLOG.md`](NIGHTLY_DEVELOPMENT_BACKLOG.md).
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

Sprint acceptance reports under `docs/SPRINT_*`, older AE audits, and stale HEAD claims in other markdown files are **historical**. Prefer this file + [`ALPHA_1_DEVELOPMENT_LEDGER.md`](ALPHA_1_DEVELOPMENT_LEDGER.md) + [`DOC_TRUTH_MAP.md`](DOC_TRUTH_MAP.md) + [`HISTORY_INDEX.md`](HISTORY_INDEX.md).

## Next operator actions

1. Confirm Railway runtime SHA matches **`main` `ba247ab`** (or current green merge tip) before invites.
2. Run Android + iOS Telegram WebView smoke from [`CLOSED_ALPHA_PLAYTEST_NOTES.md`](CLOSED_ALPHA_PLAYTEST_NOTES.md) / [`TELEGRAM_PHONE_QA.md`](TELEGRAM_PHONE_QA.md).
3. Follow nightly RC tip CI in [`NIGHTLY_DEVELOPMENT_STATE.md`](NIGHTLY_DEVELOPMENT_STATE.md) — no auto-merge to `main`.
4. Do **not** start GEN-1 / new rooms / Open Intent expansion until authorized.

## Product direction — canonical nightly order

See [`DOC_TRUTH_MAP.md`](DOC_TRUTH_MAP.md) / [`NIGHTLY_DEVELOPMENT_BACKLOG.md`](NIGHTLY_DEVELOPMENT_BACKLOG.md) / [`NIGHTLY_AGENT_PROMPT.md`](NIGHTLY_AGENT_PROMPT.md). **Coding sole lead** = playability mandate #1–5 (STATE). **Human sole lead before invites** = WebView + Railway SHA. **DECISIONS D43.** Open Intent remains the agency *architecture* ([`OPEN_INTENT_GAMEPLAY_ROADMAP.md`](OPEN_INTENT_GAMEPLAY_ROADMAP.md) — room expansion **FROZEN**): ScenePackage → StructuredActionProposal → validator → engine resolver; **no** parallel action engine. Fantasy polish only as Alpha-path blockers vs `design/visual-reference/play-screen-fantasy-target.jpg`.
