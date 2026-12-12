# Ruleset authority — Single Rule Set (Roll&Die)

**Status:** canonical index (2025-12-12). **No mechanics live in this file.**

## Normative stack (resolve conflicts in this order)

| Rank | Layer | Role |
|------|--------|------|
| 1 | **SRD 5.1 / D&D 2014 pin** | Reference facts: `data/srd/`, `data/srd/srd51_*.json`, hooks (`srd51_*_hooks.json`). **Not** player-facing behavior until wired through engine. |
| 2 | **Roll&Die Ruleset v1** | MVP scope + intentional deviations: `app/engine/ruleset_v1.py` (`MAX_MVP_LEVEL`, `MVP_*`, `validate_mvp_creation`, `public_summary`). |
| 3 | **Engine resolvers** | Authoritative outcomes: `app/engine/*` (`service.py` routing, `class_features.py`, `spells.py`, `combat_*.py`, `race_features.py`, …). |
| 4 | **Product contracts** | Regression registry (must track engine): `docs/GAMEPLAY_CONTRACTS_V1.md`, `docs/SPELLCASTING_CONTRACT_V1.md`, sprint acceptance under `docs/archive/sprints/` (historical detail). |
| 5 | **Player design narrative** | `design/GDD.md` — vision, honest current state, **`CONTRADICTIONS`** (house rules). When GDD disagrees with engine, **engine wins** unless owner reopens CONTRADICTIONS. |
| 6 | **Director / UI / journal** | Presentation and routing only: `app/director/*`, `frontend/src/*`, narrator templates. **Must not** invent HP, slots, DC, or action economy. |

**Forbidden as parallel rules:** Open Intent proposals, DM copy, quest journal prose, or catalog tooltips that imply mechanics not implemented in rank 3.

## Mechanical facts registry (Chapter One only)

Scoped **ids** (quest flags, locations, capability keys) — not full SRD rules:

- `data/design/chapter_one_registry.yaml` + `tools/verify_mechanical_registry.py`

## SRD layer vs engine (pins)

| Concern | Pin / metadata | Engine behavior |
|---------|----------------|-----------------|
| Spells | `srd_spell_layer_facts`, hooks | `app/engine/srd_spell_effects.py` → `MODELED_SPELL_EFFECTS` + `spells.py` |
| Classes / races | `srd_class_facts.py`, `srd_race_facts.py` | `character_creation.py`, `ruleset_v1.MVP_*` |
| Combat actions | `srd51_combat_hooks.json`, `ENGINE_MODELED` resolvers | `class_features.py`, `combat_action_economy.py` |
| Chapter One surface | `chapter_one_srd_data.py` | Player-facing subset; pytest in `tests/test_chapter_one_srd_data.py` |

Gate: `tools/validate_srd_hook_graph.py`, `tests/test_srd_hook_graph.py`.

## Human-readable rules docs (secondary)

| Doc | Use |
|-----|-----|
| [`design/RULESET_v1.md`](../design/RULESET_v1.md) | Designer-facing summary (synced Step 1 — 2025-12-12) |
| [`docs/RULESET_v1.md`](RULESET_v1.md) | Short pointer to engine + creation notes |
| [`docs/COMBAT_COMPLETE_AUDIT.md`](COMBAT_COMPLETE_AUDIT.md) | Historical combat gap analysis; verify claims against current code |

**API:** `GET /reference` exposes `ruleset` from `ruleset_v1.public_summary()` and `mvp_playable` on catalog rows.

## Separate gates (do not conflate)

| Gate | Constant | Meaning |
|------|----------|---------|
| MVP level cap | `ruleset_v1.MAX_MVP_LEVEL` (5) | No XP level-ups above cap |
| Bell Warden fight | `BELL_WARDEN_MIN_LEVEL` (3) in `frontend/src/chapterOneMap.ts` + engine pit tier | Boss access, not global cap |

## Intentional deviations (owner-locked)

Listed in [`design/GDD.md`](../design/GDD.md) § **CONTRADICTIONS** (e.g. Rogue L1 bonus Hide, DC 12 Stealth hide, house XP, craft imbue vs Magic Weapon). **Do not “SRD-correct” these without owner decision.**

## Chapter One — monster resist/immunity on weapon hits (non-goal)

**Chapter One does not promise** full SRD monster **resistance, immunity, or vulnerability** on **player weapon hits**. Enemy weapon swings likewise skip typed mitigation in the engine (see `SRD_UNMAPPED_MONSTER_TRAITS` in `app/engine/encounters.py`, e.g. `shadow`).

**Typed damage** is applied only where spell effects are **modeled** (`MODELED_SPELL_EFFECTS` / `srd_spell_effects.py`) — e.g. Sacred Flame **radiant** vs shadow — not as a general weapon damage-type layer.

Player-facing honesty: [`design/GDD.md`](../design/GDD.md) § **Known gaps** (same non-goal).

## Doc sync — Step 1 (2025-12-12, text-only)

Aligned to engine @ same commit:

- **35** `MODELED_SPELL_EFFECTS` — `GAMEPLAY_CONTRACTS_V1`, `SPELLCASTING_CONTRACT_V1`, `design/RULESET_v1.md`, `GAMEPLAY_COMPLETENESS_AUDIT_V1`
- **Level cap 5** — sprint 35 contract row; design RULESET L4–L5 table (modeled vs UI caveats)
- **Rogue Hide L1** bonus + DC 12 — `design/RULESET_v1.md`, `docs/RULESET_v1.md` (house rules in GDD CONTRADICTIONS unchanged)
- **Cleric L2** Aid + Prayer of Healing — `design/RULESET_v1.md` §3 / §8

Historical sprint acceptances under `docs/archive/sprints/` may still say cap 3 or 11 spells — **contracts + this file** win for regressions.

## Step 2 — owner decisions closed (2025-12-12)

Binding defaults (reasoning delegation): [`RULESET_STEP2_OWNER_DECISIONS.md`](RULESET_STEP2_OWNER_DECISIONS.md).  
Cross-walk: [`RULESET_CONTRACT_MATRIX.md`](RULESET_CONTRACT_MATRIX.md).

**CI (doc drift):** `tools/validate_ruleset_doc_sync.py` + `tests/test_ruleset_authority_contract.py` in the `contracts` job — reads `ruleset_v1` / `MODELED_SPELL_EFFECTS` directly (**no** `ruleset_v1` re-export slice; item **10** skipped).

**Locked without new owner fork:** cap **5**, **35** modeled spells, Rogue **L1 Hide + DC 12**, Cleric **L2 Aid/Prayer**, solo MVP combat profile, catalog show + `effect_modeled` cast block, Life domain only mechanical subclass, imbue craft, GDD **CONTRADICTIONS** binding. Bell Warden **L3** gate separate from cap.

## Deferred mechanical forks

Engine/gameplay changes require explicit owner approval — full list in [`RULESET_STEP2_OWNER_DECISIONS.md`](RULESET_STEP2_OWNER_DECISIONS.md) § **Deferred mechanical forks** (SRD Hide revert, cap 3, 11 spells, full multi-combat, bulk pin spells, new subclass mechanics, racial trait expansion, CONTRADICTIONS revert).

## Audit items — doc/policy resolution (Step 2)

| # | Topic | Step 2 outcome |
|---|--------|----------------|
| 1 | Subclass + lineage | Flavor-only except **Life domain** — documented in matrix |
| 2 | Deferred racial traits | Stay deferred |
| 3 | Catalog vs modeled UX | Show catalog, block non-modeled cast (keep) |
| 4 | Pin spell bulk import | No bulk expansion |
| 5 | Simplified combat | Keep MVP solo profile |
| 6 | Uncanny / Destroy Undead | Keep grants; doc playtest note only |
| 7 | Wizard tradition | Stay deferred at L2 |
| 8 | House rules vs SRD | CONTRADICTIONS binding — see Step 2 decisions |

## Mirrors / duplicates

- `.agent/docs-buffer/docs/*` — push-safe copy of selected docs; **flush** merges into `docs/`. Prefer editing one side per [`/.agent/docs-buffer/README.md`](../.agent/docs-buffer/README.md).
- `.cursor/rules/layer-source-of-truth.mdc` — operational mirror; mechanical SOT remains engine + this stack.