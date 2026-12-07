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

## Smallest shared interfaces to grow next

1. **Feature resources** — done for short-rest exhaustibles (`feature_resources.py`).
2. **Capability discovery** — ScenePackage `capabilities` includes skills/expertise/level/class plus class/race features and spell lists. `validator.validate_proposal` rejects **unavailable** class powers only; available powers pass through to GameEngine. Bandit Open Intent never intercepts class features (Second Wind mid-fight must reach the engine). Explicit social wording maps to Persuasion/Deception/Intimidation; generic talk clarifies instead of rewriting from proficiency.
3. **Effect source + duration** — conditions already carry source/round; concentration is separate. Unify only when a playable duration spell forces it.
4. **Do not rewrite** working Fighter/Rogue/Wizard/Cleric cast and combat paths for cleanliness.

## DM integration

`build_scene_package` includes a read-only `capabilities` block (`class_features`, `race_features`, `skill_proficiencies`, `expertise_skills`, prepared/known spells, exhaustible resource catalog, level/class/race/`in_combat`). Combat UI still gates class powers from character payload fields. Open Intent maps free text onto existing resolvers only — at Bandit Camp, social phrasing preserves Persuasion / Deception / Intimidation into `skill_challenges.try_skill_challenge` (not a forced Bluff rename). Capabilities inform honesty; they do not grant mechanical rights.

## What not to touch now

- Big-bang CharacterState migration of all booleans
- Multiplayer participants model
- GEN-1 / second action engine
- Billing / Railway / merge to `main`
- Sanctuary dirty tree (leave unstaged)
- Lowering vault / Bell Warden gates

## Phase 2 Vertical Finish (shipped)

- Fighter / Cleric / Wizard primaries on the Chapter One spine (`fighter-dueling-finish`, `cleric-channel-finish`, `wizard-cantrip-finish`).

## Phase 3A Bandit Open Intent (this stage)

- Free-text stealth / persuade / intimidate / bluff at existing Bandit Camp → engine skill challenge → `bandit_shrine_evidence` (+ ledger) → Caldus `vault_briefed_bandits` → reload.
- Shared path: `bandit_open_intent` → ScenePackage interactions → `validator` (capabilities) → `skill_challenges` → campaign facts / quest flags.
- Primary Mini App proof: `phase3a-bandit-open-intent.spec.ts` (Liora). No second resolver; no new location.
