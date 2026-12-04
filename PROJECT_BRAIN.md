# PROJECT_BRAIN.md - Solo D&D 5e

> Current source of truth. Code is authoritative; update this summary when behavior changes.

- **Repository:** [RadaCz/DoupeDraka](https://github.com/RadaCz/DoupeDraka) (`D:\DoupeDraka`)
- **Development branch:** **`main`** only.
- **Last updated:** 2026-12-04 (DM-2B shipped on `main`)
- **Verified application HEAD:** `c7c2e16` on **`main`** — DM-2B living first-session NPCs; CI run **[47348334479](https://github.com/RadaCz/DoupeDraka/actions/runs/47348334479)** 6/6 SUCCESS. Canonical status: [`docs/REPO_STATUS_CURRENT.md`](docs/REPO_STATUS_CURRENT.md).
- **Adventure Director arc on `main`:** DM-1 → DM-1.1 → DM-2A → **DM-2B** complete; **DM-3 Campaign Memory** and **GEN-1 seed-based generation** not started.
- **Railway:** GitHub-connected deployment **exists**; **runtime SHA not verified** in maintainer audit — confirm in Railway. Optional self-hosted path: [`docs/STAGING_RUNBOOK_V1.md`](docs/STAGING_RUNBOOK_V1.md) (historical “first deploy” wording may still appear in sprint docs).
- **Fyzické Telegram WebView QA:** Android / iOS **NOT TESTED** — separate from Playwright; **not** a blocker for ordinary local development ([`docs/SPRINT_38_TELEGRAM_QA_PROTOCOL.md`](docs/SPRINT_38_TELEGRAM_QA_PROTOCOL.md)).
- **Alembic head:** **`v006`** on `main` (journal `resolution_json`). **Billing Sprint 37.4** (`billing_settlement`) **deferred** — not in application code.
- **Normal paid narration (debit/refund):** **NOT TESTED** bez provozního providera na stagingu.
- **External verification:** real Telegram visual QA and Docker/Postgres in production-like deploy remain **UNVERIFIED** by the maintainer.

## 1. Directives

- Act as lead developer; be concise, use evidence, and never claim unverified work is complete.
- Preserve deterministic engine ownership of mechanics. LLM is a prose narrator only.
- New persisted fields need defaults for old payloads; update every affected client and test.
- Prefer surgical changes and existing patterns. Run relevant backend/frontend/E2E checks.
- Do not enable payments or expose credentials as part of routine development.

## 2. Product and invariants

Solo D&D 5e is a Telegram Mini App with an English default UI and Czech UI **with diacritics** (`i18n.tsx` + `applyCzechDiacritics` backfill for legacy keys). Presentation catalog: `localization/chapter_one_display.json`. Players create a hero through **Character Creation V2** (9-step wizard or quick/preset paths using the same engine rules): MVP **four races** and **four classes**, **six playable backgrounds** (each with a one-shot chapter feature in `background_features.py`), standard array, class/background skills, equipment packages, cleric/wizard spell picks, narrative personality fields. Additional SRD backgrounds remain reference-only in `/reference`. **Chapter one** has **six main** locations (bell quest → vault → Bell Warden) plus **three optional** sites — nine nodes on the map. Other SRD races/classes remain reference-only in `/reference`.

`app/engine/` owns dice, HP, XP, spell slots, encounters, location transitions, quest flags, ActionIntent routing, and costs. It has no database, Telegram, or LLM calls. The API persists engine outcomes and journal events before streaming narration. Invalid/no-op actions do not spend **narrator credits** (⚡).

Do not conflate resources:
- `spell_slots`: class-based casting capacity;
- `CharacterState.mana`: legacy character field, not used to cast;
- `users.energy_tenths`: narrator credits (⚡), integer tenths — optional narration quality, not spell slots or pay-to-win;
- `gold`: in-world currency; **Nib shop** (healing potion, shortsword +1) spends gold via engine shop intents — no real-money payments.

## 3. Current implementation

- Python/FastAPI async backend, SQLAlchemy, SQLite development DB, Alembic; PostgreSQL URL support and CI migration job on `main`.
- React 18/Vite Telegram Mini App: Adventure, Map, Character, Quests, Journal, Settings, Tools. Character inventory supports grouped items, equip (engine `EQUIP` intent), and healing potion use via the same `/actions` pipeline as combat chips. Telegram chrome: single MainButton handler, `themeChanged`/`viewportChanged`, error panel retry vs dismiss.
- Version fence and idempotency receipts protect turns; SSE narrates after commit with offline fallback.
- Narration: `app/narrator.py` + `app/ai/` (Ollama when configured). **Pro tier is disabled** in API/UI until an OpenRouter adapter exists.
- **Lite** narration is free and uses the offline narrator only (no paid external API). **Normal** requires a configured external provider and debits ⚡ only when paid narration lands. New accounts start with 100.0 ⚡. No payment gateway is connected. **E3** (dice v1.1, `explore_track`) is **paused** — not in the engine.
- Spell MVP supports 8 caster classes, cantrips, selected level-1/2/3 modeled effects (e.g. Fireball), **Shield reaction** (+5 AC), rest recovery, **MVP level cap 5** (Batch 3).
- Combat V2 UI: arena, battlefield track (ft/m), action economy chips, Sprint (Action Dash), weapon/spell range denial, flee/disengage — engine authoritative via `combat_tactics` on API.
- Six engine-owned locations, travel gating for vault/pit, bell quest with persistent `bell_acquired`, Bell Warden boss flag `chapter_one_complete`. Quest intents require explicit player commands to Caldus/Nib.
- **Chapter One ScenePackage** (`app/director/scene_package.py`): deterministic interactions, UI chips, NPC presence, description facts. **Lite** maps NL via aliases; **Normal** proposes allowed `interaction_id` only. Engine `npc_interactions.resolve_npc_talk` serves contextual Mara/Caldus/Nib dialogue beside quest steps (DM-2B).
- Historical patch scripts are preserved under `tools/archive/` and are not maintained utilities.

## 4. Current priorities

1. Keep **Railway** deploy aligned with green `main` CI; record deploy SHA in ops notes (dashboard).
2. **Fyzické Telegram WebView QA** Android + iOS when validating launcher UX (`docs/TELEGRAM_MOBILE_QA_V1.md`) — not required for everyday local dev.
3. Closed beta playtest (10–15 players, Czech UI, Lite default) after deploy + device PASS.
4. Ship from **`main`** (CI green on commit; device QA before closed beta sign-off).
5. **DM-3 Campaign Memory** then **GEN-1** procedural campaigns — after beta learnings (not duplicate DM-2B).
6. Campaign depth after chapter one: optional sites, longer routes, balance (30+ minutes).
7. OpenRouter provider and re-enable Pro tier only with a real adapter (**Pro NOT AVAILABLE** in API/UI today).
8. Real-money payments **NOT ENABLED**; multiplayer and Redis remain deferred.

See [ROADMAP.md](./ROADMAP.md) for statuses, [docs/MASTER_PLAN_STATUS.md](./docs/MASTER_PLAN_STATUS.md) for master-plan etapy, [docs/SPRINT_38_RELEASE_CANDIDATE_STATUS.md](./docs/SPRINT_38_RELEASE_CANDIDATE_STATUS.md) for Alpha RC truth, and [CHANGELOG.md](./CHANGELOG.md) for session history.

## 5. Documentation map

- [DECISIONS.md](./DECISIONS.md) - D1-D27.
- [docs/ARCHITECTURE.md](./docs/ARCHITECTURE.md) - runtime, boundaries, transaction flow.
- [docs/ENGINE.md](./docs/ENGINE.md) - game rules and modeled limits.
- [docs/CONTENT.md](./docs/CONTENT.md) - location/campaign content.
- [docs/DEPLOYMENT.md](./docs/DEPLOYMENT.md) - local, Telegram, database, Docker, CI.
- [README.md](./README.md) - player-facing scope and quickstart.
