# Repository status — current truth

**Canonical snapshot:** read this file first for HEAD, CI, and milestone status. Other docs should link here instead of competing. Older sprint acceptance docs are **historical** unless they link here.

| Field | Value |
|-------|--------|
| **Primary branch** | **`main`** |
| **Git `main` HEAD** | `caaf903` — Open Intent Cellar M1 |
| **Working tree** | **Open Intent M1.1** regression fixes (uncommitted) + unrelated dirty PR screenshots — **not pushed** |
| **Last remote CI on HEAD** | [#313](https://github.com/RadaCz/DoupeDraka/actions) @ `caaf903` — backend regressions in `test_cellar_panel` (Lite pry→force, Normal fake-id). **M1.1 fixes in working tree**; remote green **not yet re-verified**. |
| **Prior CI** | #311 @ `6b33230` (mid-reload E2E) failure; #310 @ `fc35315` failure; last known full green application CI historically @ earlier SHAs — **do not claim green on current tip** |
| **Alembic head (ship)** | **`v006`** — `events.resolution_json`; CI runs `alembic upgrade head` |
| **Billing Sprint 37.4** | **`billing_settlement`** flow **DEFERRED** (not in app tree) |
| **Railway deployment** | **EXISTS** (GitHub-connected). **Runtime commit SHA was not independently verified**. |
| **Android / iOS Telegram WebView QA** | **NOT TESTED** (physical devices) |
| **Player playtest** | **PARTIAL** — local ASGI API CS free-text Cellar playpass (M1.1); physical Telegram / facilitator **NOT TESTED** |
| **Normal provider / billing smoke** | **NOT TESTED** on production-like hosting |

## Branch policy

- **`main` is the only active development branch.**
- Do not use `clean-main` (remote removed).

## Shipped on `main` (recent product)

| Concern | Commit | Status |
|---------|--------|--------|
| Action Outcome + rejected visibility + chip priority + complete-ui | `9248f5f` | **ON MAIN** |
| Lite NPC talk → ScenePackage interactions | `82d51d6` | **ON MAIN** |
| Scene-aware Lite before talk passthrough | `fc35315` | **ON MAIN** |
| Mid-adventure reload → continue via UI | `6b33230` | **ON MAIN** (local E2E verified; remote CI not green) |
| Persistent Adventure Scene Context (Play) | `39bde6b` | **ON MAIN** — uses `character.scene_package`; collapsible card; screenshots under `docs/pr-screenshots/scene-context/` |

## Working tree — Open Intent M1.1 (stabilize)

Roadmap: [`OPEN_INTENT_GAMEPLAY_ROADMAP.md`](OPEN_INTENT_GAMEPLAY_ROADMAP.md). M1 shipped on `caaf903`.

| Concern | Status |
|---------|--------|
| CI #313 `test_lite_maps_cellar_phrases` (bare pry → force) | **FIXED** locally |
| CI #313 `test_normal_maps_only_allowed_interaction` | **FIXED** locally (no bare-open bind; Normal upgrades soft narrative) |
| Lite pry/force/tool honesty | **FIXED** locally |
| Validator approach / target / item honesty | **FIXED** locally |
| Related backend pytest | **PASS** locally (104) |
| Local ASGI API CS playpass | **DONE** (no seeded flags/inventory) |
| Full remote CI / Telegram WebView / closed-beta READY | **NOT VERIFIED** |

**Boundaries (unchanged):** engine owns mechanics; ScenePackage read-only; Lite offline; Normal propose-only + existing billing; **no** second action engine.

## Adventure Director (product truth)

| Milestone | Status |
|-----------|--------|
| **DM-1 → DM-2B** | **IMPLEMENTED** on `main` |
| **DM-3 — Structured Campaign Memory** | **IMPLEMENTED** |
| **DM-4.1 / DM-4.2 / DM-4.3** | **IMPLEMENTED** |
| **Integrated Gameplay Contract** | **ON MAIN** (`9248f5f`+) |
| **Persistent Scene Context UI** | **ON MAIN** (`39bde6b`) |
| **Open Intent — Cellar vertical slice** | **ON MAIN** (`caaf903`); **M1.1 stabilize** in working tree |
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

1. **Uncanny Dodge:** frontend reaction chip without matching engine resolver — **UI/engine mismatch**.
2. **Darkvision:** data contract exists; no complete lighting exploration mechanic.
3. **GEN-1:** no `CampaignBlueprint` in `app/`.
4. **Open Intent beyond Cellar:** Chapter One–wide natural language still Phase 2–3 of the roadmap.
5. **Duplicate travel chips** in some ScenePackage chip sets — pre-existing; not a Scene Context regression.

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

1. Review Open Intent Cellar working tree; authorize commit/push when ready.
2. Confirm CI #312 E2E fix lands green (heading selector + Scene Context).
3. Confirm Railway deploy SHA matches intended `main` commit.
4. Physical WebView QA ([`SPRINT_38_TELEGRAM_QA_PROTOCOL.md`](SPRINT_38_TELEGRAM_QA_PROTOCOL.md)).
5. Do **not** start GEN-1 until authorized.

## Product direction — Open Intent Gameplay

Natural-language player agency is the current gameplay priority. Implementation roadmap: [`OPEN_INTENT_GAMEPLAY_ROADMAP.md`](OPEN_INTENT_GAMEPLAY_ROADMAP.md). Extends ScenePackage → StructuredActionProposal → validator → engine resolver; forbids a parallel action engine.
