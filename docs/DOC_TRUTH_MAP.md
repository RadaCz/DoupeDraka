# Documentation truth map — Doupě Draka

**Living.** Owner-readable index so agents and humans know which markdown is current vs archival.  
**Code + GitHub Actions beat every doc.** If this map disagrees with `NIGHTLY_DEVELOPMENT_STATE.md` tip facts, believe STATE + CI, then fix this file.

**Last aligned:** 2025-12-16 — AGENTS router + AGENT_CONTRACT §19 dedup; authority hierarchy in AGENT_CONTRACT §6; tip per STATE Snapshot.

---

## Začni tady (≈10 minut)

0. [`design/GDD.md`](../design/GDD.md) — **povinně celé, dřív než cokoliv jiného.** Přeskočení je procesní chyba.
1. [`NORTH_STAR.md`](NORTH_STAR.md) — condensed product + release north star.
2. [`EXECUTION_SEQUENCE.md`](EXECUTION_SEQUENCE.md) — **teď / pak** (jediná lineární fronta).
3. [`TERMINOLOGY_GLOSSARY.md`](TERMINOLOGY_GLOSSARY.md) — MERGED **1–10** index, master, Produktová mapping; layer vs tranche.
4. **Tento soubor** — živá vs historická hierarchie (níže).
5. [`CORE_LOOP.md`](CORE_LOOP.md) — co hráč opakuje každý tah.
6. [`NIGHTLY_DEVELOPMENT_STATE.md`](NIGHTLY_DEVELOPMENT_STATE.md) — tip SHA + CI; pointer na SEQUENCE head.
7. [`MERGED_WORK_QUEUE.md`](MERGED_WORK_QUEUE.md) — MERGED **1–10** detail (závislosti, §).
8. Minulost? → [`HISTORY_INDEX.md`](HISTORY_INDEX.md) nebo `git log` — **ne** 100 sprint MD najednou.
9. UI práce? → **otevři PNG/JPG** v `docs/product-reality-check-screenshots/`, relevantní `docs/pr-screenshots/`, a `design/visual-reference/play-screen-fantasy-target.jpg`.

**Pravidlo:** kód + CI + STATE > všechno ostatní.

---

## Sole product lead (do not invent a parallel track)

**Coding agents:** Complete Player Experience / Chapter One — finish remaining mechanical and consequence gaps on the **existing** path (no new rooms). Live stage tip: [`NIGHTLY_DEVELOPMENT_STATE.md`](NIGHTLY_DEVELOPMENT_STATE.md). Product definition: [`design/GDD.md`](../design/GDD.md).

**Humans (before closed invites):** Android + iOS Telegram WebView smoke + Railway runtime SHA confirm (`CLOSED_ALPHA_PLAYTEST_NOTES.md`, `TELEGRAM_PHONE_QA.md`). Invite/release gate — does **not** block nightly coding.

**Then:** closed invites (Lite free) → Normal DM monetization → fantasy UI feel polish only as Alpha-path blockers vs `design/visual-reference/play-screen-fantasy-target.jpg`.

**Freeze (rooms/non-goals only):** new locations, further Open Intent room modules, GEN-1, parallel action engines — **not** class/spell/economy/inventory MVP playability.

Alpha Stage A–C Mini App slices are **DONE** on `main`. They are not the next **coding** lead. Friends-play blind spots stay human-gated.

**Stale pointers:** sprint bodies under `docs/archive/sprints/SPRINT_*` may cite old HEAD/CI (e.g. `b3ba284` RED) — prefer STATE + REPO_STATUS + this map; do not mass-delete sprint history.

---

## Living control docs (read / update these)

Hard living set for agents (always):

| Doc | Role |
|-----|------|
| [`../design/GDD.md`](../design/GDD.md) | Authoritative game design: vision, lessons as principles, honest current state, SRD map |
| [`RULESET_AUTHORITY.md`](RULESET_AUTHORITY.md) | **Single Rule Set** index: normative stack SRD 5.1 → `ruleset_v1` → engine; Step 2 decisions + CI doc sync |
| [`RULESET_CONTRACT_MATRIX.md`](RULESET_CONTRACT_MATRIX.md) | Engine ↔ doc cross-walk (constants, house rules, tests) |
| [`RULESET_STEP2_OWNER_DECISIONS.md`](RULESET_STEP2_OWNER_DECISIONS.md) | Binding Step 2 owner defaults + deferred mechanical forks |
| [`../AGENTS.md`](../AGENTS.md) | **Entry router** + authority hierarchy (process depth → [`AGENT_CONTRACT.md`](../AGENT_CONTRACT.md)) |
| [`../AGENT_CONTRACT.md`](../AGENT_CONTRACT.md) | **Binding** agent/operator contract (skills, gates, AUTONOMIE) |
| [`../app/rate_limit_policy.py`](../app/rate_limit_policy.py) | Canonical SlowAPI route inventory + allowlist (CI: `tests/test_rate_limit_route_gate.py`) |
| [`../.github/PULL_REQUEST_TEMPLATE.md`](../.github/PULL_REQUEST_TEMPLATE.md) | PR blast-radius + rate-limit slice checklist |
| [`CORE_LOOP.md`](CORE_LOOP.md) | Player beat + Mini App feel contract |
| [`NIGHTLY_DEVELOPMENT_STATE.md`](NIGHTLY_DEVELOPMENT_STATE.md) | Tip SHA, green CI, in-progress, blockers |
| [`EXECUTION_SEQUENCE.md`](EXECUTION_SEQUENCE.md) | Linear **teď / pak** — sole execution order SOT |
| [`CI_AND_QUEUE_FOUNDATION.md`](CI_AND_QUEUE_FOUNDATION.md) | Push → CI gate → verify → autoadvance → one-push → Ch1 design contract gates |
| [`MERGED_WORK_QUEUE.md`](MERGED_WORK_QUEUE.md) | MERGED items **1–10** index + row detail |
| [`TERMINOLOGY_GLOSSARY.md`](TERMINOLOGY_GLOSSARY.md) | Queue numbering + layer/tranche vocabulary |
| [`NORTH_STAR.md`](NORTH_STAR.md) | Condensed north star; links execution ladder |
| [`NIGHTLY_DEVELOPMENT_BACKLOG.md`](NIGHTLY_DEVELOPMENT_BACKLOG.md) | Prioritized player-value backlog |
| [`REPO_STATUS_CURRENT.md`](REPO_STATUS_CURRENT.md) | Canonical HEAD / CI / milestone snapshot |
| [`QA_PLAYTEST_PROTOCOL.md`](QA_PLAYTEST_PROTOCOL.md) | Unified physical Telegram / invite QA SSOT |
| [`CLOSED_ALPHA_PLAYTEST_NOTES.md`](CLOSED_ALPHA_PLAYTEST_NOTES.md) | Invite + WebView checklist (W1–W11 detail) |
| [`TELEGRAM_PHONE_QA.md`](TELEGRAM_PHONE_QA.md) | Device QA result table |
| [`PRODUCT_FUN_THESIS.md`](PRODUCT_FUN_THESIS.md) | Fun/retention thesis + RC feel checklist |
| [`FRIENDS_PLAYTEST_GUIDE.md`](FRIENDS_PLAYTEST_GUIDE.md) | CS+EN friends invite handout |
| [`HISTORY_INDEX.md`](HISTORY_INDEX.md) | Chronology spine (not a backlog) |
| This file | Living vs historical map + visual gates |

Also living (update when touching that area):

| Doc | Role |
|-----|------|
| [`GAME_DESIGN_RECOMMENDATION.md`](GAME_DESIGN_RECOMMENDATION.md) | Architektura pro frontu **17–30** (snapshot DTO, intent pipeline, scene-first shell) — Rada / owner |
| [`NIGHTLY_AGENT_PROMPT.md`](NIGHTLY_AGENT_PROMPT.md) | Full nightly operating prompt |
| [`NIGHTLY_CLOUD_AGENT_SETUP.md`](NIGHTLY_CLOUD_AGENT_SETUP.md) | Cloud/CI/Railway safety |
| [`ALPHA_1_DEVELOPMENT_LEDGER.md`](ALPHA_1_DEVELOPMENT_LEDGER.md) | Concise Alpha/RC handoff ledger |
| [`../ROADMAP.md`](../ROADMAP.md) | Thin current arc + historical snapshots |
| [`../PROJECT_BRAIN.md`](../PROJECT_BRAIN.md) | Owner summary of invariants |
| [`../README.md`](../README.md) | Player/quickstart entry (“Začni tady”) |
| [`../DECISIONS.md`](../DECISIONS.md) | Decision log |
| [`../CHANGELOG.md`](../CHANGELOG.md) | Session history |
| [`NIGHTLY_DEVELOPMENT_LOG.md`](NIGHTLY_DEVELOPMENT_LOG.md) | Append-only nightly run log |
| [`LOCATION_ART_BRIEFS.md`](LOCATION_ART_BRIEFS.md) | Chapter One missing location plate commission pack (style: `whispering-cellar.webp`) |
| [`ARCHITECTURE_ASSESSMENT.md`](ARCHITECTURE_ASSESSMENT.md) | 2026-12-06 test-layer / structural honesty assessment (STATE § Architecture assessment) |

**Authority hierarchy (2025-12):** GDD (product) → AGENT_CONTRACT (process) → RULESET_AUTHORITY (mechanics pins) → STATE (handoff snapshot) → code/CI on exact SHA → scoped SOT docs → historical. **Execution order:** EXECUTION_SEQUENCE only. **Avoid duplicate “current work” docs:** REPO_STATUS and this map index truth; ROADMAP / LEDGER / MASTER_PLAN_STATUS are pointers or historical — not competing queues.

---

## MANDATORY visual gates (every UI change)

Agents **must open and look at** the image files — not only paths in markdown — before claiming a UI change is done or “matches fantasy target.”

| Gate | Path | When |
|------|------|------|
| **Product reality baseline** | `docs/product-reality-check-screenshots/` | Before/after UI work that changes Overview / Play / Character / More chrome |
| **PR / slice screenshots** | `docs/pr-screenshots/` | Relevant subfolder at **320 / 375 / 430** when present |
| **Fantasy target** | `design/visual-reference/play-screen-fantasy-target.jpg` | Fantasy Play / Combat / Character / hub feel work |

**Rules**

- Playwright Chromium screenshots **≠** Telegram WebView acceptance.
- Do **not** overwrite dirty user `docs/pr-screenshots/**` unless `E2E_WRITE_PR_SCREENSHOTS=1` (GHA `visual` job sets this).
- Listing a path without opening the PNG/JPG does **not** satisfy this gate.

---

## Historical / frozen (museum — do not drive nightly priority)

| Doc / glob | Status |
|------------|--------|
| [`OPEN_INTENT_GAMEPLAY_ROADMAP.md`](OPEN_INTENT_GAMEPLAY_ROADMAP.md) | **Architecture contract still valid**; room-expansion phases **FROZEN** |
| [`MASTER_PLAN_STATUS.md`](MASTER_PLAN_STATUS.md) | Historical master-plan + thin pointer — SHAs often stale |
| [`PRODUCT_REALITY_CHECK.md`](PRODUCT_REALITY_CHECK.md) | Nov 2025 audit — historical; screenshots folder still a **living visual gate** |
| `docs/archive/sprints/SPRINT_*` | Sprint archives — **HISTORICAL**; use [`HISTORY_INDEX.md`](HISTORY_INDEX.md) then open one file if needed |
| `docs/archive/qa/PHYSICAL_TELEGRAM_QA_*`, `TELEGRAM_MOBILE_QA_V1` | Superseded by [`QA_PLAYTEST_PROTOCOL.md`](QA_PLAYTEST_PROTOCOL.md) |
| `docs/*_ACCEPTANCE*.md`, old combat/AE audits | Historical unless REPO_STATUS marks open |
| `docs/CLOSED_BETA_*`, Sprint 37/38 release packs | Prefer `CLOSED_ALPHA_PLAYTEST_NOTES.md` for current RC |
| `design/miniapp-*.md`, older design briefs | Design archive unless REPO_STATUS says otherwise |
| [`../design/direction.md`](../design/direction.md) | **Historical / deferred light parchment theme** — conflicts with shipped Fantasy Play dark chrome. Do not drive Mini App work. Owner decision pending (GDD proposal: keep Fantasy live). |
| Nightly “push and stop until CI” / Phase-2-after-playtest wording in old prompts | **Obsolete workflow** — AGENTS + STATE win: continuous slices; playtest parallel; Phase 2 already shipped |

When editing a historical file, keep banner: **HISTORICAL — prefer STATE / REPO_STATUS / DOC_TRUTH_MAP / HISTORY_INDEX.**

**Do not** mega-rewrite or delete sprint history. **Do not** invent a parallel “mega status” or MASTER_PRODUCT_SPEC doc.

### Live visual authority

| Doc | Role |
|-----|------|
| [`../design/FANTASY_PLAY_VISUAL_SYSTEM.md`](../design/FANTASY_PLAY_VISUAL_SYSTEM.md) | **Live** Mini App fantasy chrome (dark stone/metal/gold + Scene Context parchment) |
| [`../design/visual-reference/play-screen-fantasy-target.jpg`](../design/visual-reference/play-screen-fantasy-target.jpg) | Fantasy composition target (must open image files) |
| [`../design/direction.md`](../design/direction.md) | Deferred / historical light theme — not the coding lead |

---

## Remaining doc debt (honest, non-blocking)

- Many `archive/sprints/SPRINT_*` bodies still claim old HEAD/CI (banner + HISTORY_INDEX is enough).
- `CHANGELOG.md` “Unreleased” can lag tip; STATE is authoritative for nightly tip.
- Deep README spell-effect prose may drift from casting contracts — fix when touching casting UX.
- Czech product UI uses diacritics (reconciled vs old D19 ASCII claim); technical ids/keys may stay English.
- Owner must confirm visual: Fantasy live vs resurrecting `direction.md` parchment-light.
