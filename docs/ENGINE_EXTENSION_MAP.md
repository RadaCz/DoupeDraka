# Engine extension map (code-grounded)

Focused inventory — extension priorities for Chapter One. Not a rewrite plan. Authority: code + tests + [`NIGHTLY_DEVELOPMENT_STATE.md`](NIGHTLY_DEVELOPMENT_STATE.md). Vocabulary (SOT layer vs SRD tranche): [`TERMINOLOGY_GLOSSARY.md`](TERMINOLOGY_GLOSSARY.md).

## Exact tip when written

| Field | Value |
|-------|--------|
| Branch | `agent/nightly-development` |
| Tip (docs) | sync with engine commit after tranche 7 skills |
| Tip (engine) | `18509d0` — SRD import tranche **spellcasting** (`srd51_spellcasting_hooks.json`, `test_srd_spellcasting_layer.py`) |
| Prior tranche | `fa84d78` — races; `8f4edcf` — classes; `61ce4fd` — monsters; `6d52158` — equipment; `e1b1bcf` — damage |
| Last verified green (agent) | `e1b1bcf` — see STATE § Snapshot; tip CI not re-fetched (`gh` unauthenticated locally) |

## Three architectural tiers (not “SOT layer”)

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
| **SRD pin facts (metadata + Ch1 supplements)** | `srd_catalog.py`, `srd_class_facts.py`, `srd_race_facts.py`, `srd_condition_facts.py`, `srd_equipment_facts.py`, `srd_monster_facts.py`, `srd_monster_traits.py`, `srd_spell_effects.py`, `srd_bandit_attacks.py`, `srd_shadow_drain.py` | Class layer hooks + save proficiencies + hit die pin; race speed; condition id gate vs `SRD_CONDITION_RULES`; weapon/armor dice + finesse; monster ranged/melee pin vs `MONSTERS`; spell effect coverage — **not** a second resolver |
| **Journal resolution beats** | `turn_resolution.py` `finalize_turn_resolution`, `service._finalize_turn_result`, `api.commit_action_turn` | Structured `resolution.beats` on `EventRecord.resolution_json`; API skips re-finalize after `resolve_action` (ARCH-1.2) |

## SRD step-zero skeleton (LANDED `b464827` + `eede4db` lineage)

| Module | Consumed by | Test kotva |
|--------|-------------|------------|
| `srd_class_facts.py` (+ `data/srd/srd51_class_hooks.json`) | **SRD import tranche — classes** (tranche 5); Ch1 MVP feature hook slots; `character_creation.py` save proficiencies | `test_srd_class_layer.py`, `test_srd_generic_resolvers.py` |
| `srd_race_facts.py` (+ `data/srd/srd51_race_hooks.json`) | **SRD import tranche — races** (tranche 6); Ch1 MVP trait hook slots; race speed / pin coverage | `test_srd_race_layer.py`, `test_srd_generic_resolvers.py` |
| `srd_skill_facts.py` (+ `data/srd/srd51_skill_hooks.json`) | **SRD import tranche — skills** (tranche 7); 18 pin abilities + Ch1 bandit-camp DC hooks; `SKILL_ABILITIES` parity | `test_srd_skill_layer.py`, `test_srd_generic_resolvers.py`, `test_srd_chapter_one_hooks.py` |
| `srd_combat_facts.py` (+ `data/srd/srd51_combat_hooks.json`) | **SRD import tranche — combat** (tranche 8); 12 pinned PDF combat rules + economy slot map + Ch1 bandit surprise/OA hooks | `test_srd_combat_layer.py`, `test_srd_generic_resolvers.py` |
| `srd_spellcasting_facts.py` (+ `data/srd/srd51_spellcasting_hooks.json`) | **SRD import tranche — spellcasting** (tranche 9); 9 pinned PDF rules + 6 cast-pipeline hooks (slots, prep, concentration DC) | `test_srd_spellcasting_layer.py`, `test_srd_generic_resolvers.py` |
| `srd_condition_facts.py` | Pin ↔ `conditions.SRD_CONDITION_RULES` key gate | same + `test_srd_extract_gate.py` |
| `srd_damage_facts.py` (+ `data/srd/srd51_damage_type_hooks.json`) | **SRD import tranche — damage** (tranche 2) + modeled spell damage hooks | `test_srd_damage_type_layer.py`, `test_srd_extract_gate.py` |
| `srd_equipment_facts.py` (+ `data/srd/srd51_equipment_hooks.json`) | **SRD import tranche — equipment** (tranche 3); pin records + Ch1 hooks; `equipment.py` finesse + damage dice | `test_srd_equipment_layer.py`, `test_srd_generic_resolvers.py`, `test_srd51_chapter_one.py` |
| `srd_monster_facts.py` (+ `data/srd/srd51_monster_hooks.json`) | **SRD import tranche — monsters** (tranche 4); Ch1 ``MONSTERS`` template pin map + hooks; traits consume mapping | `test_srd_monster_layer.py`, `test_srd_generic_resolvers.py` |
| `srd_monster_traits.py` | `encounters.build_monster` ranged profile supplements | same + `test_srd_bandit_crossbow.py` |
| `srd_spell_effects.py` | Modeled spell effect coverage vs pin (`eede4db`) | `test_srd_spell_effects.py` |
| `srd_bandit_attacks.py` (+ `data/srd/srd51_bandit_attacks.json`) | Bandit light crossbow pin vs `resolve_monster_ranged_shot_from_pin` | `test_srd_generic_resolvers.py` |
| `srd_shadow_drain.py` | Shadow STR drain (partial SRD spawn rule) | `test_srd_shadow_strength_drain.py` |

No bulk import of 319 spells / 334 monsters — vertical slices only per [`MERGED_WORK_QUEUE.md`](MERGED_WORK_QUEUE.md) SRD-C.

## Game design contract gates (owner standing)

Research: session `695f7ab0-2c98-486e-b828-e4d28a99a3b0`. CI **contracts** pytest bundle:

| Gate | Artifact / tool | Test |
|------|------------------|------|
| Hook FK + resolver graph | `tools/validate_srd_hook_graph.py`, `data/srd/srd51_*_hooks.json` | `tests/test_srd_hook_graph.py` |
| Ch1 encounter budget (2024 XP) | `tools/encounter_budget_2024.py` | `tests/test_chapter_one_encounter_budget.py` |
| Mechanical registry + grep | `data/design/chapter_one_registry.yaml`, `tools/verify_mechanical_registry.py` | `tests/test_mechanical_registry.py` |

Skill: [`agent-skills/game-design-contract-gates.md`](agent-skills/game-design-contract-gates.md). Cursor: [`.cursor/rules/game-design-standing.mdc`](../.cursor/rules/game-design-standing.mdc).

**Ch1 SRD scoped closure (local, row 10):** `chapter_one_srd_data.chapter_one_srd_scoped_closure_ready()` — MERGED item **4** gate plus SRD tranches **2–10** alignment (class/race/spell layer ↔ `srd51_chapter_one_hooks.json`); hook FK via `tools/validate_srd_hook_graph.py`. Pytest `test_chapter_one_srd_scoped_closure_gate` + `test_chapter_one_srd_item4_closure_gate` in `tests/test_chapter_one_srd_data.py`.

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

## Chapter One — SRD krok 1 (první vrstva mapy)

**Účel:** Pojmenovat jen to, s čím hráč v Chapter One **skutečně vstupuje do interakce nebo boje** — ne celý pin (319 kouzel / 334 monsterů). Inventura pinu vs engine: [SRD krok 1 entity inventory](95f19ad9-85fe-46a6-8a98-d37fc73c8279); počty lokálně `PYTHONPATH=. python docs/archive/temp/srd_inventory_scratch.py`. Scénová realita: `locations.encounter_pool`, `encounters.MONSTERS`, `MODELED_SPELL_EFFECTS`, `chapter_one_catalog`, boss `bell_warden`, bandit camp, vault `ghoul`/`shadow`, market Nib / lektvarová ekonomie (`design/GDD.md` spine).

**Mimo Ch1 (out of scope):** ~284 pin kouzel bez `MODELED_SPELL_EFFECTS`; ~317 pin monsterů bez `MONSTERS` šablony (vč. draci); **8** nepřítomných MVP tříd (`barbarian`, `bard`, … — pouze `reference.CLASS_SPECS`); `ogre` má šablonu, ale **není** v žádném Ch1 `encounter_pool`; ~362 magic items bez generického resolveru; Detect Magic / Sanctuary — GDD gap, ne Ch1 lead.

**Priorita (extension map only — not MERGED P0–P4):** **P0** = spine-blocking row; **P1** = Ch1 depth; **P2** = pool-only / dedicated e2e. Bandit moral **#3** **DONE**; scoped Ch1 SRD **HOTOVO** (řádek **10**); execution head = [`EXECUTION_SEQUENCE.md`](EXECUTION_SEQUENCE.md) řádek **13** backbone closeout; billing (**MERGED 6**) po SRD bloku + backbone closeout.

| SRD import tranche (planned backlog) | Align s SEQUENCE | Vzor |
|--------------------------------------|------------------|------|
| **4** Monsters | **LANDED** (tranche slice) | `srd_monster_facts` + `srd51_monster_hooks.json`; traits pin map via facts |
| **5** Classes | **LANDED** (`8f4edcf`) | `srd_class_facts` + `srd51_class_hooks.json` |
| **6** Races | **LANDED** (tranche slice) | `srd_race_facts` + `srd51_race_hooks.json`; mechanics in `race_features.py` |
| **7** Skills | **LANDED** (tranche slice) | `srd_skill_facts` + `srd51_skill_hooks.json`; Ch1 DC hooks + `SKILL_ABILITIES` pin parity |
| **8** Combat | **LANDED** (`6d254dc`) | `srd_combat_facts` + `srd51_combat_hooks.json` |
| **9** Spellcasting | **LANDED** (`18509d0`) | `srd_spellcasting_facts` + `srd51_spellcasting_hooks.json` |
| **10** Spells | **LANDED** (`c1d9e04`) | Ch1 spell pin batch + `srd_spell_layer_facts`; ne bulk 319 |
| **MERGED 6** Billing | Po SRD bloku | Postgres 37.4 per push |

| Kategorie | Entita (SRD id / engine key) | Priorita | Důvod | Autorita dnes (modul) | Test kotvy (pytest / e2e) |
|-----------|------------------------------|----------|-------|------------------------|----------------------------|
| Povolání | `fighter` | P0 | Bandit boj + všechny primary finish cesty | `ruleset_v1.MVP_CLASSES`, `character_creation.py` | `test_srd51_chapter_one.py`, `fighter-dueling-finish.spec.ts` |
| Povolání | `rogue` | P0 | Stealth / evidence / craft primary | stejné | `test_srd51_chapter_one.py`, `rogue-spark-imbue.spec.ts` |
| Povolání | `cleric` | P0 | Channel + léčení na spine | stejné | `test_srd51_chapter_one.py`, `cleric-channel-finish.spec.ts` |
| Povolání | `wizard` | P0 | Cantrip/slot boj na spine | stejné | `test_srd51_chapter_one.py`, `wizard-cantrip-finish.spec.ts` |
| Class feature | `use_second_wind` | P0 | Mid-fight heal; musí projít Open Intent → engine | `class_features.py`, `feature_resources.py` | `fighter-second-wind-shadow.spec.ts`, `test_srd_class_hit_dice.py` |
| Class feature | `spell_slots` + cast path (Cleric/Wizard) | P0 | Kouzla na journey | `spells.py`, `service.py` | `test_chapter_one_combat_spells.py`, `spellcasting-integrity.spec.ts` |
| Class feature | `use_action_surge`, `fighting_style` (Dueling) | P1 | Fighter primary finále | `class_features.py`, `equipment.py` | `fighter-dueling-finish.spec.ts`, `class-identity.spec.ts` |
| Class feature | `sneak_attack`, Hide, Cunning Action | P1 | Rogue Warden DPR + mobilita | `class_features.py` | `rogue-hide-shadow.spec.ts`, `rogue-sneak-attack-shadow.spec.ts`, `rogue-cunning-action.spec.ts` |
| Class feature | `use_turn_undead`, `use_preserve_life` | P1 | Cleric undead pool + burst heal | `class_features.py`, `UNDEAD_MONSTER_KEYS` | `cleric-channel-finish.spec.ts`, `cleric-channel-divinity.spec.ts` |
| Class feature | `use_arcane_recovery` | P1 | Wizard rest loop | `class_features.py` | `test_srd51_chapter_one.py` (rest notes), level journeys |
| Rasa | `human`, `elf`, `dwarf`, `halfling` | P1 | Jediné hratelné rasy Ch1 | `ruleset_v1.MVP_RACES`, `race_features.py` | `test_srd51_chapter_one.py` |
| Rasový trait | Lucky, Darkvision, Dwarven Resilience (modeled) | P2 | Pasivní; deferred (Trance, …) neblokuje Ch1 | `race_features.py` | `test_srd51_chapter_one.py` |
| Kouzlo (MODELED) | **Fire Bolt** | P1 | Wizard primary cantrip | `chapter_one_srd_data.CHAPTER_ONE_P1_MODELED_SPELL_KEYS`, `MODELED_SPELL_EFFECTS`, `spells.py` | `test_chapter_one_srd_data.py`, `wizard-cantrip-finish.spec.ts`, `test_chapter_one_combat_spells.py` |
| Kouzlo (MODELED) | **Magic Missile**, **Shield** | P1 | Wizard slot / reaction na spine | stejné | `chapter-one-complete-ui.spec.ts` helpers, `reactive-spellcasting.spec.ts` |
| Kouzlo (MODELED) | **Mage Armor** | P1 | Wizard AC prep | stejné | `wizard-mage-armor.spec.ts` |
| Kouzlo (MODELED) | **Sacred Flame** | P1 | Cleric radiant cantrip | stejné | `cleric-sacred-flame-shadow.spec.ts`, `cleric-channel-finish.spec.ts` |
| Kouzlo (MODELED) | **Bless** | P1 | Cleric concentration na Warden | stejné, `concentration.py` | `cleric-bless.spec.ts` |
| Kouzlo (MODELED) | **Healing Word**, **Cure Wounds** | P1 | Cleric heal na spine | stejné | `cleric-cure-wounds.spec.ts`, `test_chapter_one_journey.py` (`use potion`) |
| Kouzlo (MODELED) | **Inflict Wounds**, **Sleep**, **Ray of Frost** | P2 | Creation swaps + cellar cast e2e | `spells.py` | `cleric-inflict-wounds.spec.ts`, `wizard-sleep.spec.ts`, `wizard-ray-of-frost.spec.ts` |
| Kouzlo (MODELED) | **Light**, **Guidance**, **Spare the Dying** | P2 | Utility cantrips (Ch1 holes) | stejné | `wizard-light.spec.ts`, `cleric-spare-the-dying.spec.ts`, `test_srd_ch1_four_holes.py` |
| Kouzlo (MODELED) | **Guiding Bolt**, **Thunderwave** (registry) | P2 | Modeled, mimo každý primary UI proof | `test_chapter_one_combat_spells.py` | same file |
| Monstrum | `bandit` | P0 | Camp boje; crossbow spare | `chapter_one_srd_data.CHAPTER_ONE_BANDIT_MONSTER_KEYS`, `encounters.MONSTERS` | `test_chapter_one_srd_data.py`, `test_srd_bandit_crossbow.py`, `bandit-camp-skill.spec.ts` |
| Monstrum | `bandit_captain`, `bandit_captain_alerted` | P0 | Evidence fight / underlevel varianta | `chapter_one_srd_data`, `encounters.resolve_bandit_captain_encounter_key` | `test_chapter_one_srd_data.py`, `chapter-one-complete-ui.spec.ts`, `phase3a-bandit-open-intent.spec.ts` |
| Monstrum | `shadow` | P1 | Crypt echo; Strength drain | `chapter_one_srd_data.CHAPTER_ONE_P1_SPINE_MONSTER_KEYS`, `encounters.py`, `srd_shadow_drain.py` | `test_chapter_one_srd_data.py`, `test_srd_shadow_strength_drain.py`, `rogue-hide-shadow.spec.ts` |
| Monstrum | `ghoul` | P1 | Paralyzing claws (vault/crypt pools) | `encounters.py`, `combat_effects.py` | `ghoul-paralysis-combat.spec.ts` |
| Monstrum | `skeleton` | P1 | Undead + Turn Undead | `encounters.py` | `cleric-channel-finish.spec.ts` |
| Monstrum | `bell_warden` (house boss) | P1 | Finále Pit, level gate | `encounters.py`, `bell_warden_boss.py` | `bell-warden-ui.spec.ts`, `test_chapter_one_boss.py` |
| Monstrum | `goblin`, `kobold`, `wolf` | P1 | Cellar / travel pools | `locations.py`, `encounters.py` | `chapter-one-quest.spec.ts`, `alpha-chapter-ui-stage-cellar.spec.ts` |
| Monstrum | `hobgoblin`, `orc`, `dire_wolf` | P1 | Market / camp / vault pools | `locations.py` | `test_srd51_chapter_one.py` (longsword damage line) |
| Monstrum | `giant_spider`, `cultist`, `animated_armor` | P2 | Pool-only random fights | `locations.py` | `test_srd51_chapter_one.py` (template registry) |
| Stav / efekt | `paralyzed` (ghoul claws) | P1 | CON save → skip turn | `conditions.py` | `ghoul-paralysis-combat.spec.ts`, `test_srd_spell_consumer.py` |
| Stav / efekt | `dazed` (Bell Chorus) | P1 | Warden phase-II Wis save | `bell_warden_boss.py` | `bell-warden-ui.spec.ts` |
| Stav / efekt | `turned` | P1 | Cleric vs undead | `conditions.py`, `use_turn_undead` | `cleric-channel-finish.spec.ts` |
| Stav / efekt | invisible / Hide → Sneak Attack | P1 | Rogue damage pipeline | `conditions.py` | `rogue-sneak-attack-shadow.spec.ts` |
| Stav / efekt | shadow Strength drain (1d4 STR) | P1 | Partial SRD spawn rule | `srd_shadow_drain.py` | `test_srd_shadow_strength_drain.py`, `fighter-second-wind-shadow.spec.ts` |
| Stav / efekt | concentration (Bless, Mage Armor, …) | P1 | Buff spells na journey | `concentration.py` | `cleric-bless.spec.ts`, `wizard-mage-armor.spec.ts` |
| Stav / efekt | `frightened`, `blinded`, `poisoned` (attack hooks) | P2 | SRD clause subset | `conditions.py`, `SRD_CONDITION_RULES` | `test_srd51_chapter_one.py`, `test_srd_condition_attack_rules.py` |
| Stav / efekt | Sleep → unconscious | P2 | Wizard slot e2e | `spells.py` | `wizard-sleep.spec.ts`, `test_chapter_one_combat_spells.py` |
| Dovednost | **Stealth** (camp DC **13**) | P0 | Phase 3A + chip sneak | `chapter_one_srd_data.BANDIT_CAMP_STEALTH_DC` → `skill_challenges.py`, `bandit_open_intent` | `test_chapter_one_srd_data.py`, `phase3a-bandit-open-intent.spec.ts`, `bandit-camp-skill.spec.ts` |
| Dovednost | **Persuasion**, **Deception**, **Intimidation** (DC **14**) | P0 | Open Intent social evidence | `chapter_one_srd_data.BANDIT_CAMP_SOCIAL_DC` + `BANDIT_CAMP_SOCIAL_SKILL_KEYS` → `skill_challenges.py` | `test_chapter_one_srd_data.py`, `phase3a-bandit-open-intent.spec.ts`, `chapter-one-alternate-path.spec.ts` |
| Dovednost | Perception / Investigation (explore survey) | P1 | Clues všech místností | `chapter_one_catalog`, `discoveries.py` | `crypt-open-intent.spec.ts`, `corridor-open-intent.spec.ts` |
| Vybavení | MVP zbraně + zbroje (`longsword`, `shortsword`, `light-crossbow`) | P1 | Start gear + bandit crossbow | `equipment.py` | `test_srd51_chapter_one.py`, `test_srd_bandit_crossbow.py` |
| Vybavení | `healing potion` (drink + shop item) | P0 | Moral „help“ + Nib shop | `chapter_one_srd_data.HEALING_POTION_ITEM_KEY`, `service.py`, `moral_choices.py` | `test_chapter_one_srd_data.py`, `test_ae1_consequences.py`, `test_chapter_one_journey.py` |
| Vybavení | Magic Weapon **craft imbue** (ne spell slot) | P1 | Rogue spark primary; GDD CONTRADICTION | `item_crafting.py` | `rogue-spark-imbue.spec.ts`, `green-crafted-imbue.spec.ts` |
| Ekonomika | `healing_potion_price_gp` + surcharges (owed / refuse / altar / vault) | P0 | Nib ceny nesou moral residue — ne SRD NPC | `chapter_one_srd_data.CHAPTER_ONE_HEALING_POTION_ECONOMY`, `economy_balance.py` | `test_chapter_one_srd_data.py`, `test_ae1_consequences.py`, `bandit-moral-aftermath-ui-playpass.spec.ts` |
| Ekonomika | `mc_bandit_owed`, refuse IOU flags | P0 | Help vs refuse → market heat (**#3**) | `chapter_one_srd_data` moral flag catalog, `bandit_moral_aftermath.py`, `campaign_facts.py` | `test_chapter_one_srd_data.py`, `test_world_continuity_bandit_mercy_nib.py`, `test_campaign_facts.py` |
| Ekonomika | Quest gold + explore scavenge | P1 | Pacing k Warden L3 | `economy_balance.py`, `quests.py` | `test_sprint22_chapter_one_completion.py` |
| Narrative (non-SRD) | Zraněný bandita — `mc_wounded_bandit_*` moral | P0 | Moral hook, ne `MONSTERS` entita | `chapter_one_srd_data` MORAL_* catalog, `moral_choices.py`, `chapter_one_catalog` | `test_chapter_one_srd_data.py`, `bandit-moral-aftermath-ui-playpass.spec.ts` |
| Narrative (non-SRD) | `bandit_shrine_evidence`, ledger | P0 | Social → Caldus vault brief | `chapter_one_srd_data.BANDIT_SHRINE_EVIDENCE_FLAG` → `skill_challenges.FLAG_EVIDENCE`, `campaign_facts.py` | `test_chapter_one_srd_data.py`, `vault-captive-pit-ui.spec.ts`, `chapter-one-spine-ui.spec.ts` |
| Metadata | Pin `srd_spell_facts` / slovník | P1 | UI honesty; ne cast resolver | `srd_catalog.py`, `reference.py` | `test_srd_spell_consumer.py`, `test_srd_5ebits_pin.py` |
| Harness | Continue / Map / Quests nav anchor | P1 | Jeden běh na CI shard; lokální `regression` dedupe | `e2e-harness-config.mjs` | `continue-map-quests-nav.spec.ts`, `test_e2e_harness_validation.py` |

**Počet řádků tabulky:** 51 (bez hlavičky). **Pin snapshot:** modeled kouzla 35/319; `MONSTERS` 17/334; MVP povolání 4/12 — viz STATE § SRD 5.1 začlenění.
