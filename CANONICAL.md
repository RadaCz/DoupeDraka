# CANONICAL.md — which document owns which topic

**Updated:** 2026-12-07.  
**Hierarchy:** code + CI, then [`docs/NIGHTLY_DEVELOPMENT_STATE.md`](docs/NIGHTLY_DEVELOPMENT_STATE.md) for the live tip. [`design/GDD.md`](design/GDD.md) owns vision, scope, the content map, and the development order. This file only names the canonical reference for each topic.

## 1) One source per topic

| Topic | Canonical source |
|-------|------------------|
| Vision, scope, content map, development order | [`design/GDD.md`](design/GDD.md) |
| How to run and build | [`README.md`](README.md) |
| Milestone timeline | [`ROADMAP.md`](ROADMAP.md) |
| Orientation index | [`PROJECT_BRAIN.md`](PROJECT_BRAIN.md) |
| Live tip, CI, current slice, single-writer | [`docs/NIGHTLY_DEVELOPMENT_STATE.md`](docs/NIGHTLY_DEVELOPMENT_STATE.md) |
| What to build next on that slice | [`docs/NIGHTLY_DEVELOPMENT_BACKLOG.md`](docs/NIGHTLY_DEVELOPMENT_BACKLOG.md) |
| Run log | [`docs/NIGHTLY_DEVELOPMENT_LOG.md`](docs/NIGHTLY_DEVELOPMENT_LOG.md) |
| HEAD / milestone snapshot | [`docs/REPO_STATUS_CURRENT.md`](docs/REPO_STATUS_CURRENT.md) |
| Agent operating rules | [`AGENTS.md`](AGENTS.md) |
| Living vs historical docs | [`docs/DOC_TRUTH_MAP.md`](docs/DOC_TRUTH_MAP.md) |
| Architecture and turn transaction | [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) |
| Engine rules as implemented | `app/engine/*` (prose in [`docs/ENGINE.md`](docs/ENGINE.md) is secondary) |
| Player loop | [`docs/CORE_LOOP.md`](docs/CORE_LOOP.md) |
| Billing words (Adventure Mana vs spell slots) | This file §2, then [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) |
| Open Intent contract (rooms frozen) | [`docs/OPEN_INTENT_GAMEPLAY_ROADMAP.md`](docs/OPEN_INTENT_GAMEPLAY_ROADMAP.md) |
| Closed alpha / phone QA | [`docs/CLOSED_ALPHA_PLAYTEST_NOTES.md`](docs/CLOSED_ALPHA_PLAYTEST_NOTES.md), [`docs/TELEGRAM_PHONE_QA.md`](docs/TELEGRAM_PHONE_QA.md) |
| Privacy | [`docs/PRIVACY_AND_DATA.md`](docs/PRIVACY_AND_DATA.md) |
| Decisions | [`DECISIONS.md`](DECISIONS.md) |
| Chronology | [`docs/HISTORY_INDEX.md`](docs/HISTORY_INDEX.md) |
| Cloud agent safety | [`docs/NIGHTLY_CLOUD_AGENT_SETUP.md`](docs/NIGHTLY_CLOUD_AGENT_SETUP.md) |

`docs/SPRINT_*`, old acceptance packs, and [`docs/MASTER_PLAN_STATUS.md`](docs/MASTER_PLAN_STATUS.md) are historical. Do not take a product order from them.

## 2) Contested terms

| Term | Meaning | Not this |
|------|---------|----------|
| **Adventure Mana / ⚡** (`users.energy_tenths`) | Narrator billing credits. Lite is free. Normal debits only when paid narration is delivered. | Spell fuel. Hit points. |
| **Spellcasting** | Spell slots only. | Adventure Mana. `CharacterState.mana`. |

`CharacterState.mana` still exists in code as a legacy field. It does not cast spells and it is not Adventure Mana. Do not delete the player-facing Mana wording in README to “clean this up.”

## 3) Hybrid combat

Evaluate only. The owner cancelled implementation. Do not build a second combat UI or a second resolver. The note in the GDD is the design record.

## 4) Update rule

Update this file in the same commit when the canonical owner of a topic changes, or when the meanings in §2 change. Do not copy vision or the development order into this file.
