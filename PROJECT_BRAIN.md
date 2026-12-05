# PROJECT_BRAIN.md - Solo D&D 5e

> Current source of truth summary. **Code is authoritative.** Canonical HEAD/CI/milestones: [`docs/REPO_STATUS_CURRENT.md`](docs/REPO_STATUS_CURRENT.md).

- **Repository:** [RadaCz/DoupeDraka](https://github.com/RadaCz/DoupeDraka) (`D:\DoupeDraka`)
- **Development branch:** **`main`** only.
- **Last updated:** 2026-12-05 (Open Intent Cellar + Scene Context docs sync)
- **Git `main` HEAD:** `39bde6bc4ddda91aeb0d41ae159e4316f239dc2e` — persistent Adventure Scene Context on Play.
- **Working tree:** **Open Intent Milestone 1** (Whispering Cellar) **locally complete**, uncommitted; E2E heading fix for Scene Context; unrelated dirty screenshots. **Do not claim pushed.**
- **Adventure Director:** DM-1 → DM-4.3 + Integrated Gameplay Contract + mid-reload proof **on `main`**. Scene Context UI **on `main`**. Open Intent Cellar **local DoD met** (pytest + API approach stamps). **GEN-1** **not implemented**. Product **not READY** — CI #312 E2E red; WebView untested.
- **Railway:** GitHub-connected deployment **exists**; **runtime SHA not verified** — confirm in Railway. Optional self-hosted path: [`docs/STAGING_RUNBOOK_V1.md`](docs/STAGING_RUNBOOK_V1.md).
- **Fyzické Telegram WebView QA:** Android / iOS **NOT TESTED** — separate from Playwright; **not** a blocker for ordinary local development ([`docs/SPRINT_38_TELEGRAM_QA_PROTOCOL.md`](docs/SPRINT_38_TELEGRAM_QA_PROTOCOL.md)).
- **Alembic head:** **`v006`** on `main`. **Billing Sprint 37.4** (`billing_settlement`) **deferred**.
- **Normal paid narration (debit/refund):** **NOT TESTED** without an operational provider on staging.
- **External verification:** real Telegram visual QA and production-like deploy SHA remain **UNVERIFIED**.
- **Canonical status:** [`docs/REPO_STATUS_CURRENT.md`](docs/REPO_STATUS_CURRENT.md). Open Intent plan: [`docs/OPEN_INTENT_GAMEPLAY_ROADMAP.md`](docs/OPEN_INTENT_GAMEPLAY_ROADMAP.md).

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
- **Chapter One ScenePackage** (`app/director/scene_package.py`): deterministic interactions, UI chips, NPC presence, objects, risks, description facts, **campaign_recall**. **Lite** maps NL via aliases + cellar open-intent; **Normal** proposes allowed `interaction_id` only.
- **Play Scene Context UI** (`AdventureSceneContext`): persistent collapsible card from `character.scene_package` (place, NPCs, objects, risks, objective) after turns and reload — not only on first visit.
- **Action Outcome:** rejected/clarification visible in UI; engine remains sole mechanical authority.
- **DM-3 Campaign Memory:** `app/campaign_facts.py` stable facts on `CharacterState`, provenance stamp in API, ScenePackage/dossier/narrator recall. Lite NPC lines remain quest-flag templates.
- **DM-4.1:** Mara waterway warning → River Athletics ferry secure → Mara acknowledgement + Crypt travel **suggestion** (no new map gate).
- **Open Intent (Cellar, local complete):** natural CS/EN approaches (inspect / listen / pry+tool / force / find support / negation / behind-panel) → `StructuredActionProposal` → existing handlers; API keeps `approach` on Action Outcome `resolution`.
- Exploration: focused discoveries/handlers first; **generic D6 `_explore` still runs** after one-shots are exhausted.
- Historical patch scripts are preserved under `tools/archive/` and are not maintained utilities.

## 4. Current priorities

1. Land **Open Intent Cellar** + Scene Context E2E heading fix (authorized commit); get **CI green** on tip.
2. Keep **Railway** deploy aligned with green `main` CI; record deploy SHA in ops notes (dashboard).
3. **Fyzické Telegram WebView QA** Android + iOS when validating launcher UX (`docs/TELEGRAM_MOBILE_QA_V1.md`) — not required for everyday local dev.
4. Closed beta playtest (10–15 players, Czech UI, Lite default) after deploy + device PASS.
5. Expand Open Intent across Chapter One handlers (roadmap Phases 2–3) only after Cellar playtest.
6. **GEN-1** only after explicit authorization.
7. OpenRouter provider and re-enable Pro tier only with a real adapter (**Pro NOT AVAILABLE** in API/UI today).
8. Real-money payments **NOT ENABLED**; multiplayer and Redis remain deferred.

See [ROADMAP.md](./ROADMAP.md) for statuses, [docs/MASTER_PLAN_STATUS.md](./docs/MASTER_PLAN_STATUS.md) for master-plan etapy, [docs/SPRINT_38_RELEASE_CANDIDATE_STATUS.md](./docs/SPRINT_38_RELEASE_CANDIDATE_STATUS.md) for Alpha RC historical truth, and [CHANGELOG.md](./CHANGELOG.md) for session history.

## 5. Documentation map

- [docs/REPO_STATUS_CURRENT.md](./docs/REPO_STATUS_CURRENT.md) — **canonical HEAD / CI / milestones**.
- [docs/OPEN_INTENT_GAMEPLAY_ROADMAP.md](./docs/OPEN_INTENT_GAMEPLAY_ROADMAP.md) — natural-language agency plan + Cellar slice.
- [DECISIONS.md](./DECISIONS.md) - D1–D39+.
- [docs/ARCHITECTURE.md](./docs/ARCHITECTURE.md) - runtime, boundaries, transaction flow.
- [docs/ENGINE.md](./docs/ENGINE.md) - game rules and modeled limits.
- [docs/CONTENT.md](./docs/CONTENT.md) - location/campaign content.
- [docs/DEPLOYMENT.md](./docs/DEPLOYMENT.md) - local, Telegram, database, Docker, CI.
- [README.md](./README.md) - player-facing scope and quickstart.
- Keep **ROADMAP.md**, **PROJECT_BRAIN.md**, **DECISIONS.md**, **CHANGELOG.md**, and **docs/REPO_STATUS_CURRENT.md** in sync on every product milestone (committed or working-tree).
