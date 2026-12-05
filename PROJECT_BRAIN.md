# PROJECT_BRAIN.md - Solo D&D 5e

> Current source of truth summary. **Code is authoritative.** Canonical HEAD/CI/milestones: [`docs/REPO_STATUS_CURRENT.md`](docs/REPO_STATUS_CURRENT.md).

- **Repository:** [RadaCz/DoupeDraka](https://github.com/RadaCz/DoupeDraka) (`D:\DoupeDraka`)
- **Development branch:** **`main`** only.
- **Last updated:** 2026-12-05 (Alpha 1.0 Phase A.1 docs consistency)
- **Git `main` HEAD:** `67348f0239d24c30dc1e2dace860e2f28a948a4a` — documentation-only rebaseline.
- **Application feature baseline:** `617c8ac385b9669630d2c568e52cd52a6b4709f7` — DM-4.1 Mara waterway; application CI **[47487730761](https://github.com/RadaCz/DoupeDraka/actions/runs/47487730761)** 6/6 SUCCESS.
- **Documentation commit CI:** [47490036399](https://github.com/RadaCz/DoupeDraka/actions/runs/47490036399) @ `67348f0` — **not verified green** at last check (run still in progress).
- **Adventure Director on `main`:** DM-1 → DM-1.1 → DM-2A → DM-2B → **DM-3 Campaign Memory** → **DM-4.1 Mara waterway** shipped. **DM-4** (full exploration continuity) **not complete**. **DM-4.2** proposed. **GEN-1** (`CampaignBlueprint`) **not implemented**.
- **Railway:** GitHub-connected deployment **exists**; **runtime SHA not verified** — confirm in Railway. Optional self-hosted path: [`docs/STAGING_RUNBOOK_V1.md`](docs/STAGING_RUNBOOK_V1.md).
- **Fyzické Telegram WebView QA:** Android / iOS **NOT TESTED** — separate from Playwright; **not** a blocker for ordinary local development ([`docs/SPRINT_38_TELEGRAM_QA_PROTOCOL.md`](docs/SPRINT_38_TELEGRAM_QA_PROTOCOL.md)).
- **Alembic head:** **`v006`** on `main`. **Billing Sprint 37.4** (`billing_settlement`) **deferred**.
- **Normal paid narration (debit/refund):** **NOT TESTED** without an operational provider on staging.
- **External verification:** real Telegram visual QA and production-like deploy SHA remain **UNVERIFIED**.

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
- Spell MVP supports 8 caster classes, cantrips, selected level-1/2/3 modeled effects (e.g. Fireball, Bless, Mage Armor), **Shield reaction** (+5 AC), rest recovery, **MVP level cap 5**.
- Combat V2 UI: arena, battlefield track (ft/m), action economy chips, Sprint (Action Dash), weapon/spell range denial, flee/disengage — engine authoritative via `combat_tactics` on API. **Uncanny Dodge UI chip is currently a mismatch** (no backend resolver) — see REPO_STATUS_CURRENT.
- Six engine-owned main locations + three optional sites; travel gating for vault/pit; bell quest with persistent `bell_acquired`; Bell Warden boss with phase script + prep modifiers; quest intents require explicit player commands to Caldus/Nib.
- **Chapter One ScenePackage** (`app/director/scene_package.py`): deterministic interactions, UI chips, NPC presence, description facts, **campaign_recall**. **Lite** maps NL via aliases; **Normal** proposes allowed `interaction_id` only.
- **DM-3 Campaign Memory:** `app/campaign_facts.py` stable facts on `CharacterState`, provenance stamp in API, ScenePackage/dossier/narrator recall. Lite NPC lines remain quest-flag templates.
- **DM-4.1:** Mara waterway warning → River Athletics ferry secure → Mara acknowledgement + Crypt travel **suggestion** (no new map gate).
- Exploration: focused discoveries/handlers first; **generic D6 `_explore` still runs** after one-shots are exhausted.
- Historical patch scripts are preserved under `tools/archive/` and are not maintained utilities.

## 4. Current priorities

1. Keep **Railway** deploy aligned with green `main` CI; record deploy SHA in ops notes (dashboard).
2. **Fyzické Telegram WebView QA** Android + iOS when validating launcher UX (`docs/TELEGRAM_MOBILE_QA_V1.md`) — not required for everyday local dev.
3. Closed beta playtest (10–15 players, Czech UI, Lite default) after deploy + device PASS.
4. Ship from **`main`** (CI green on commit; device QA before closed beta sign-off).
5. **Proposed next gameplay:** **DM-4.2 Waterway Arc Completion** (Corridor stalker, alternative River approaches) — then remaining **DM-4** exploration continuity. **GEN-1** only after explicit authorization.
6. Campaign depth after chapter one: optional sites polish, longer routes, balance (30+ minutes).
7. OpenRouter provider and re-enable Pro tier only with a real adapter (**Pro NOT AVAILABLE** in API/UI today).
8. Real-money payments **NOT ENABLED**; multiplayer and Redis remain deferred.

See [ROADMAP.md](./ROADMAP.md) for statuses, [docs/MASTER_PLAN_STATUS.md](./docs/MASTER_PLAN_STATUS.md) for master-plan etapy, [docs/SPRINT_38_RELEASE_CANDIDATE_STATUS.md](./docs/SPRINT_38_RELEASE_CANDIDATE_STATUS.md) for Alpha RC historical truth, and [CHANGELOG.md](./CHANGELOG.md) for session history.

## 5. Documentation map

- [docs/REPO_STATUS_CURRENT.md](./docs/REPO_STATUS_CURRENT.md) — **canonical HEAD / CI / milestones**.
- [DECISIONS.md](./DECISIONS.md) - D1-D27+.
- [docs/ARCHITECTURE.md](./docs/ARCHITECTURE.md) - runtime, boundaries, transaction flow.
- [docs/ENGINE.md](./docs/ENGINE.md) - game rules and modeled limits.
- [docs/CONTENT.md](./docs/CONTENT.md) - location/campaign content.
- [docs/DEPLOYMENT.md](./docs/DEPLOYMENT.md) - local, Telegram, database, Docker, CI.
- [README.md](./README.md) - player-facing scope and quickstart.
