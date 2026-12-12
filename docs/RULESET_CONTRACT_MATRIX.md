# Ruleset contract matrix — engine ↔ docs

**Status:** canonical cross-walk (Step 2, **2025-12-12**).  
**Owner decisions:** [`RULESET_STEP2_OWNER_DECISIONS.md`](RULESET_STEP2_OWNER_DECISIONS.md).  
**Stack order:** [`RULESET_AUTHORITY.md`](RULESET_AUTHORITY.md).

Machine checks: `tools/validate_ruleset_doc_sync.py` + `tests/test_ruleset_authority_contract.py`.

## Global constants

| Fact | Engine source | Product contracts / docs | CI |
|------|---------------|---------------------------|-----|
| Edition label | `ruleset_v1.RULESET_EDITION` (`SRD 5.1`) | `design/RULESET_v1.md`, `GET /reference` | import in validator |
| MVP level cap **5** | `ruleset_v1.MAX_MVP_LEVEL` | `GAMEPLAY_CONTRACTS_V1` row 35; `design/RULESET_v1.md` | doc grep + pytest |
| Playable races (4) | `ruleset_v1.MVP_RACES` | `design/GDD.md`, creation wizard | import set equality optional |
| Playable classes (4) | `ruleset_v1.MVP_CLASSES` | `design/GDD.md`, creation wizard | import set equality optional |
| Modeled spell count **35** | `len(MODELED_SPELL_EFFECTS)` in `spells.py` | `GAMEPLAY_CONTRACTS_V1` row 31, `SPELLCASTING_CONTRACT_V1.md` | count + doc **35** |
| Bell Warden access **L3** | `BELL_WARDEN_MIN_LEVEL` (`chapterOneMap.ts`) + pit tier engine | `docs/RULESET_v1.md`, `RULESET_AUTHORITY.md` § Separate gates | doc **level 3** / `BELL_WARDEN` |

## House rules (GDD CONTRADICTIONS — do not SRD-correct silently)

| Player-facing rule | Engine touchpoint | Doc |
|--------------------|-------------------|-----|
| Rogue **Hide** bonus action **L1** | `class_features.try_hide_in_combat` | `design/GDD.md` CONTRADICTIONS; `design/RULESET_v1.md` |
| Hide success **Stealth ≥ 12** | same | same |
| Craft **imbue** vs catalog Magic Weapon | `item_crafting.py` | `design/GDD.md` honest state |
| Solo combat profile | `combat_*`, encounter wiring | Step 2 **A5** decision |

## Class / subclass MVP

| Class | Modeled slice (examples) | Subclass |
|-------|---------------------------|----------|
| Fighter | Second Wind, Action Surge, Extra Attack, Dueling/Defense | Flavor-only |
| Rogue | Sneak Attack, Hide house rule, Cunning Dash/Disengage L2+ | Flavor-only |
| Cleric | Channel Divinity, spells, Destroy Undead L5 | **Life domain** mechanical only |
| Wizard | Spellbook, Arcane Recovery, L3 slots L5 | **Arcane Tradition deferred** L2 |

## Spell policy

| Layer | Behavior | Doc |
|-------|----------|-----|
| Pin / catalog | Reference names, hooks in `data/srd/` | SRD tranche artifacts |
| Modeled (35) | Resolver tuples in `srd_spell_effects.py` | `SPELLCASTING_CONTRACT_V1.md` |
| UI cast gate | Block when `effect_modeled` false | `spellbook.ts`, `tools.py` spell library |

## Regression tests (representative)

| Concern | Tests |
|---------|--------|
| Spell count / cast integrity | `test_spells.py`, `test_sprint31_spellcasting_integrity.py` |
| Level cap L1–L5 | `test_sprint35_*`, `test_mvp_class_mechanics.py` |
| Ch1 SRD honesty | `test_chapter_one_srd_data.py` |
| Ruleset doc drift | `test_ruleset_authority_contract.py` |

## Out of scope (deferred forks)

See [`RULESET_STEP2_OWNER_DECISIONS.md`](RULESET_STEP2_OWNER_DECISIONS.md) § **Deferred mechanical forks**.