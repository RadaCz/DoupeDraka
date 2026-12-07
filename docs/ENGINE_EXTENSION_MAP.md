# Engine extension map (code-grounded)

Focused inventory after Fighter CI repair (`ebc1d5b`). Not a rewrite plan. Authority: code + tests + `NIGHTLY_DEVELOPMENT_STATE.md`.

## Exact tip when written

| Field | Value |
|-------|--------|
| Branch | `agent/nightly-development` |
| Tip | `ebc1d5b` — Wizard full-resource long rest no-op + Fighter e2e HP typing |
| Prior Fighter product | `61dea4d` |
| Last verified green | `d7339e7` (do not copy onto later SHAs until CI says so) |

## Three layers (as they exist)

| Layer | Where | Role today |
|-------|--------|------------|
| Content / SRD catalogs | `data/srd/**`, `app/engine/srd_catalog.py` | Reference facts (spell school/range, condition IDs). **Not** effect resolution. |
| Rules engine | `app/engine/*` | Sole mechanical authority (attacks, rests, spells, features, persistence fields). |
| DM / UI | `app/director/*`, Mini App | Intent → ScenePackage → existing resolvers; narrates outcomes. |

## What is already shared / reusable

| Mechanism | Module | Consumed by |
|-----------|--------|-------------|
| Action economy | `combat_action_economy.py` | Combat spells, class powers, end-turn |
| Reactions / OA | `combat_reactions.py` | Movement leave-melee |
| Concentration + Mage Armor / Bless / SoF | `concentration.py` | Spell cast + rest clear |
| Conditions apply/query | `conditions.py` | Turned, Sanctuary (dirty), frightened, … |
| Save-effect definitions | `combat_effects.py` `SaveEffectDefinition` | Hazard / enemy saves |
| Hit dice | `class_hit_dice.py` | Short/long rest |
| Level HP / ASI gates | `level_progression.py` + `class_features.apply_level_up_*` | Level-up |
| ScenePackage | `director/scene_package.py` | Open Intent validation |
| **Short-rest exhaustible restore** | `feature_resources.py` | Fighter SW/Surge, Cleric Channel (via `on_*_rest_class_features`) |

## What is class-/race-conditional

| Area | Evidence |
|------|----------|
| CharacterState booleans | `models.py`: `second_wind_available`, `action_surge_available`, `channel_divinity_available`, `arcane_recovery_*`, `extra_attack_available`, `uncanny_dodge_available`, `destroy_undead_available` |
| Feature activation | `class_features.py` — `use_second_wind`, `use_action_surge`, `use_turn_undead`, `use_preserve_life`, sneak/cunning, … |
| Fighting styles / domains | Same file + creation defaults |
| Race traits | `race_features.py` — Darkvision, Lucky, poison resist, Stonecunning; many catalog traits still `deferred` |
| Spell lists + effect bodies | `spells.py` (cast path shared; effects specialized) |
| Rest notes for Wizard Arcane Recovery | `on_short_rest` / `on_long_rest` (armed only on real state change after `ebc1d5b`) |

## Catalog-only (no automatic mechanics)

- `srd_catalog.srd_spell_facts` — metadata, not cast pipeline
- Extra SRD classes/races outside `ruleset_v1.MVP_*`
- `SRD_CONDITION_RULES` entries marked unmapped in `conditions.py`
- `SRD_UNMAPPED_MONSTER_TRAITS` in `encounters.py`
- Subclass / lineage flavor in Ruleset v1 notes

## Duplications / parallel paths

| Topic | Overlap |
|-------|---------|
| Equipment | `equipment.py` definitions + inventory payloads + UI |
| Class power availability | Engine booleans ↔ `frontend/src/combat/combatActions.ts` gates |
| Rest restore | Was inline `if fighter/cleric` — now table-driven in `feature_resources.py` (booleans remain) |
| Condition hooks | Per-helper queries (`player_paralyzed`, fright, turned) rather than one effect graph |

## Extensibility probe: “add Barbarian Rage”

Today you still need:

1. New `CharacterState` field (or future `feature_resources` map) + persistence/API mirror
2. One row in `feature_resources.SHORT_REST_EXHAUSTIBLE_FEATURES` (restore)
3. One `use_rage`-style handler + service routing + combat UI affordance
4. Effect duration (concentration-like or condition) — no generic Duration system yet
5. Ruleset MVP allowlist if Rage is playable creation

You should **not** need a second combat engine or a parallel rest system if you register restore + effect through shared contracts.

## Smallest shared interfaces to grow next (Cleric-facing)

1. **Feature resources** — done for short-rest exhaustibles (`feature_resources.py`).
2. **Capability discovery** — ScenePackage / DM context should surface engine facts (Channel ready, Darkvision ft, prepared spells) without inventing verbs. `public_class_feature_summary` + `race_feature_facts` exist; director does not yet consume them for capability gating.
3. **Effect source + duration** — conditions already carry source/round; concentration is separate. Unify only when Cleric duration spells force it.
4. **Do not rewrite** working Fighter/Rogue/Wizard cast and combat paths for cleanliness.

## DM integration

`build_scene_package` now includes a read-only `capabilities` block (`class_features`, `race_features`, prepared/known spells, exhaustible resource catalog). Combat UI still gates class powers from character payload fields. Open Intent must keep mapping to existing resolvers only — capabilities inform honesty, they do not invent verbs.

## What not to touch now

- Big-bang CharacterState migration of all booleans
- Multiplayer participants model
- GEN-1 / second action engine
- Billing / Railway / merge to `main`
- Sanctuary dirty tree (leave unstaged)
- Lowering vault / Bell Warden gates

## Cleric Vertical Finish will exercise

- Channel Divinity Turn Undead (existing `use_turn_undead` + undead templates including shadow)
- Sacred Flame cantrip floor (existing spell + vulnerability chip)
- Short/long rest restore via `feature_resources` (Channel)
- Primary Mini App journey → `chapter_one_complete` + reload (parity with Fighter)
- Persistence of `channel_divinity_available` / prepared kit / chapter flags
