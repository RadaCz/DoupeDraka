# PROJECT_BRAIN.md - Solo D&D 5e

> Current source of truth summary. **Code is authoritative.** Canonical HEAD/CI/milestones: [`docs/REPO_STATUS_CURRENT.md`](docs/REPO_STATUS_CURRENT.md) + nightly handoff [`docs/NIGHTLY_DEVELOPMENT_STATE.md`](docs/NIGHTLY_DEVELOPMENT_STATE.md).

- **Repository:** [RadaCz/DoupeDraka](https://github.com/RadaCz/DoupeDraka) (`D:\DoupeDraka`)
- **Stable branch:** **`main`** (human merge only). **Nightly work:** `agent/nightly-development`.
- **Last updated:** 2026-12-06 (playability mandate sole lead for coding; WebView/Railway human gate before invites).
- **Nightly tip:** follow [`docs/NIGHTLY_DEVELOPMENT_STATE.md`](docs/NIGHTLY_DEVELOPMENT_STATE.md).
- **Coding sole lead:** playability mandate #1–5 in STATE (class/spell/economy/inventory on existing Ch1). **Human sole lead before invites:** WebView + Railway SHA. **Freeze:** rooms/OI/GEN-1/parallel engines only. Stage A–C Mini App **DONE** on `main` @ `ba247ab`. Open Intent room expansion **STOPPED**. **GEN-1** not implemented. Living doc map: [`docs/DOC_TRUTH_MAP.md`](docs/DOC_TRUTH_MAP.md). Deferred NFT/shard economy vision: STATE § Future vision.
- **Railway:** GitHub-connected deployment **exists**; **runtime SHA not verified**.
- **Fyzické Telegram WebView QA:** Android / iOS **NOT TESTED** (Playwright ≠ WebView).
- **Alembic head:** **`v006`**. **Billing Sprint 37.4** deferred. Lite free + Normal paid narration contract unchanged.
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
- Combat V2 UI: arena, battlefield track (ft/m), action economy chips, Sprint (Action Dash), weapon/spell range denial, flee/disengage — engine authoritative via `combat_tactics` on API. **Uncanny Dodge** has an engine reaction path (`_resolve_uncanny_dodge_reaction`); do not reopen without a proven regression.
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

1. **Coding agents — playability mandate #1–5** — see `docs/NIGHTLY_DEVELOPMENT_STATE.md` owner mandate (Bandit echo → four-class → spells → Nib sell-loop → inventory verbs).
2. **Humans — before invites** — Android + iOS Telegram WebView + Railway SHA (`docs/CLOSED_ALPHA_PLAYTEST_NOTES.md`); does not block nightly coding.
3. Fantasy visual polish only as friends-feel / Alpha-path blockers (`design/visual-reference/play-screen-fantasy-target.jpg`). **Open images** in `docs/product-reality-check-screenshots/` + `docs/pr-screenshots/` on every UI change.
4. Keep **Railway** deploy aligned with green `main` after human merge; record deploy SHA (`ba247ab` until superseded).
5. **Do not** expand Open Intent into more rooms; Stages A–C are shipped — regression fixes only. **GEN-1** / NFT auction / shard ladder / real-money payments — deferred (see STATE Future vision).

See [docs/DOC_TRUTH_MAP.md](./docs/DOC_TRUTH_MAP.md), [ROADMAP.md](./ROADMAP.md), [docs/MASTER_PLAN_STATUS.md](./docs/MASTER_PLAN_STATUS.md) (historical etapy), and [CHANGELOG.md](./CHANGELOG.md).

## 5. Documentation map

- [docs/REPO_STATUS_CURRENT.md](./docs/REPO_STATUS_CURRENT.md) — **canonical HEAD / CI / milestones**.
- [docs/DOC_TRUTH_MAP.md](./docs/DOC_TRUTH_MAP.md) — living vs historical docs + mandatory screenshot gates.
- [docs/OPEN_INTENT_GAMEPLAY_ROADMAP.md](./docs/OPEN_INTENT_GAMEPLAY_ROADMAP.md) — agency architecture (room expansion **FROZEN**).
- [DECISIONS.md](./DECISIONS.md) - D1–D39+.
- [docs/ARCHITECTURE.md](./docs/ARCHITECTURE.md) - runtime, boundaries, transaction flow.
- [docs/ENGINE.md](./docs/ENGINE.md) - game rules and modeled limits.
- [docs/CONTENT.md](./docs/CONTENT.md) - location/campaign content.
- [docs/DEPLOYMENT.md](./docs/DEPLOYMENT.md) - local, Telegram, database, Docker, CI.
- [README.md](./README.md) - player-facing scope and quickstart.
- Keep **ROADMAP.md**, **PROJECT_BRAIN.md**, **DECISIONS.md**, **CHANGELOG.md**, and **docs/REPO_STATUS_CURRENT.md** in sync on every product milestone (committed or working-tree).
