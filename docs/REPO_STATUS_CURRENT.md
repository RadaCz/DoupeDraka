# Repository status — current truth

**Canonical snapshot:** read this file first for HEAD, CI, and milestone status. Other docs should link here instead of competing. Older sprint acceptance docs are **historical** unless they link here.

**Nightly autonomous development:** rules in [`../AGENTS.md`](../AGENTS.md); live handoff in [`NIGHTLY_DEVELOPMENT_STATE.md`](NIGHTLY_DEVELOPMENT_STATE.md) + [`NIGHTLY_DEVELOPMENT_BACKLOG.md`](NIGHTLY_DEVELOPMENT_BACKLOG.md). Agent work branch: `agent/nightly-development` (never auto-merge to `main`).

| Field | Value |
|-------|--------|
| **Primary branch** | **`main`** (stable). Agent work: **`agent/nightly-development`**. |
| **Git `main` HEAD** | `e78e381` — playtest-7 local PR-screenshot path guard (includes Open Intent M1.3 + E2E recovery + combat_tactics fix) |
| **Working tree** | Operator may have dirty `docs/pr-screenshots/**` locally — do not commit unless intentional |
| **Last remote CI green (nightly tip)** | [#47640343452](https://github.com/RadaCz/DoupeDraka/actions/runs/47640343452) @ `71afd4c` — Alpha sole-lead docs + fallen Overview clarity (Stage C product @ `f150683`) |
| **Tip CI** | Follow `NIGHTLY_DEVELOPMENT_STATE.md` — **Alpha 1.0 sole lead**; Mini App path CI-complete; Open Intent rooms **stopped**; WebView still human gate |
| **Alpha contract** | Mini App create → Cellar → decisions/combat → Ch1 locations → reload → Bell Warden → Caldus ending; Playwright ≠ WebView |
| **Alembic head (ship)** | **`v006`** — `events.resolution_json`; CI runs `alembic upgrade head` |
| **Billing Sprint 37.4** | **`billing_settlement`** flow **DEFERRED** (not in app tree) |
| **Railway deployment** | **EXISTS** (GitHub-connected). **Runtime commit SHA was not independently verified**. |
| **Android / iOS Telegram WebView QA** | **NOT TESTED** (physical devices) |
| **Player playtest** | **PARTIAL** — Playwright Mini App Open Intent UI (M1.3 + Mara Phase 3 CI #326); Telegram WebView / human fun rating **NOT TESTED** |
| **Normal provider / billing smoke** | **NOT TESTED** on production-like hosting |

## Branch policy

- **`main`** = stable baseline and intended Railway deploy source (confirm in Railway dashboard).
- **`agent/nightly-development`** = autonomous nightly commits only; draft PR for human merge; never auto-merge.
- Do not use `clean-main` (remote removed).

## Shipped on `main` (recent product)

| Concern | Commit | Status |
|---------|--------|--------|
| Action Outcome + rejected visibility + chip priority + complete-ui | `9248f5f` | **ON MAIN** |
| Lite NPC talk → ScenePackage interactions | `82d51d6` | **ON MAIN** |
| Scene-aware Lite before talk passthrough | `fc35315` | **ON MAIN** |
| Mid-adventure reload → continue via UI | `6b33230` | **ON MAIN** |
| Persistent Adventure Scene Context (Play) | `39bde6b` | **ON MAIN** |
| Open Intent Cellar through M1.3 | `b3660a5`+ | **ON MAIN** |
| E2E recovery + parallel CI suites | `1a63140` | **ON MAIN** |
| combat_tactics on settings/list (visual metres) | `d660330` | **ON MAIN** — CI **#318 green** |
| playtest-7 screenshot path guard | `e78e381` | **ON MAIN** — tip CI see #319 |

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

1. Follow nightly tip CI in [`NIGHTLY_DEVELOPMENT_STATE.md`](NIGHTLY_DEVELOPMENT_STATE.md) (last green #328 @ `8db7ebf`).
2. Confirm Railway deploys **`main` only** before enabling unattended nightly pushes ([`NIGHTLY_CLOUD_AGENT_SETUP.md`](NIGHTLY_CLOUD_AGENT_SETUP.md)).
3. Enable Cursor Automation using [`NIGHTLY_AGENT_PROMPT.md`](NIGHTLY_AGENT_PROMPT.md) when ready (CI-event trigger only).
4. Physical WebView QA ([`SPRINT_38_TELEGRAM_QA_PROTOCOL.md`](SPRINT_38_TELEGRAM_QA_PROTOCOL.md)).
5. Do **not** start GEN-1 until authorized.

## Product direction — canonical nightly order

See [`NIGHTLY_DEVELOPMENT_BACKLOG.md`](NIGHTLY_DEVELOPMENT_BACKLOG.md) / [`NIGHTLY_AGENT_PROMPT.md`](NIGHTLY_AGENT_PROMPT.md). Open Intent remains the agency path ([`OPEN_INTENT_GAMEPLAY_ROADMAP.md`](OPEN_INTENT_GAMEPLAY_ROADMAP.md)): ScenePackage → StructuredActionProposal → validator → engine resolver; **no** parallel action engine. Visual rebuild follows critical continuity — plan then vertical slices from `design/visual-reference/play-screen-fantasy-target.jpg`.
