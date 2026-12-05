# Game Engine

## Core rule

Mechanics are resolved by `app/engine/service.py`; the LLM is never an authority for
game state. Dice are rolled through the engine's injected RNG, and every effect sent
to the narrator is already resolved.

## ActionIntent routing

Player text is classified in `app/engine/intent.py` (`parse_action_intent`). Kinds
include quest, shop, use_item, attack, cast_spell, flee, defend, rest, travel,
explore, talk, rejected, ambiguous, unknown, and ability_check. `resolve_action`
branches only on `intent.kind`.

- Negation is evaluated per clause (comma/semicolon separated) in Czech and English.
  Purely negated commands return `rejected` and do not change state or spend narrator credits.
- “Nechci zaútočit, chci mluvit” resolves to talk; “don't buy a potion” is rejected.
- Conflicting positive verbs (for example rest + attack, travel + cast) return `ambiguous`.
- Chapter-one quest steps (`accept_caldus`, `ask_nib`, `return_bell`) route only through
  `intent.kind == quest` with `quest_step`. Caldus/Nib patterns require an imperative
  verb addressed to the NPC (for example “talk to Caldus about the shrine bell”);
  narrative mentions do not start quests.

## Supported actions

- Combat: attack (intent), cast (intent), flee, defend, class features that have
  engine resolvers (see below).
- Recovery: rest is a long rest outside combat; short-rest phrases recover partial HP.
- Exploration: explore/search/look around and travel-without-destination; six-sided
  encounter roll after focused discoveries are handled; safe/cooldown turn after fight or escape.
  ScenePackage chips and focused handlers (panel, river chain, crypt relic, etc.) run
  **before** generic D6 — D6 is **not** eliminated.
- Explicit travel: `travel to <connected location>` via intent travel; only connected
  and **story-unlocked** routes (vault and pit require `vault_unlocked` or
  `vault_hint_given`). See `app/engine/locations.py`. River↔Crypt edges do **not**
  require `river_chain_secured`.
- Shrine bell and chapter one: Caldus/Nib/bell return, vault hint, Bell Warden defeat;
  flags include `bell_quest_accepted`, `bell_acquired`, `bell_quest_complete`,
  `vault_hint_given`, `vault_unlocked`, `chapter_one_complete` (see [CONTENT.md](./CONTENT.md)).
- Talk: `intent.kind == talk` routes to `npc_interactions.resolve_npc_talk` for Mara,
  Caldus, and Nib at their home locations (contextual lines from **quest flags**).
  Quest advances stay in `quests.resolve_main_quest_step`.
- Unmatched free text is **fail-closed** (`intent.UNKNOWN` / clarification) — not a
  generic ability-check fallback. Chapter One NL often routes through ScenePackage
  Lite aliases / Normal allowed `interaction_id` proposals instead.

Rejected, ambiguous, and no-op actions do not change state and do not consume narrator credits.

## Campaign memory (DM-3)

Engine-authored structured facts live in `CharacterState.campaign_facts`
(`app/campaign_facts.py`): stable IDs, dedupe, bounded retention, legacy flag backfill,
and event provenance stamped after journal flush. ScenePackage / dossier / narrator
recall these facts. Lite NPC dialogue does **not** have to render every fact — it uses
flag templates in parallel.

## Combat and advancement

Ruleset v1: proficiency bonus on attacks only when the class is proficient with the
equipped weapon (`reference.CLASS_SPECS` via `equipment.weapon_proficiency`), weapon
damage dice, finesse, and initiative (1d20 + Dexterity) when a fight begins.

**Ability checks** succeed when `d20 + modifier >= DC`. Natural 20 and 1 do not
auto-pass or auto-fail ability checks (attack rolls still use crit miss on 1).

The engine applies easy/normal/hard scaling to monster stats and XP. A character
advances at most one level per resolved turn. **MVP level cap is 5**
(`MAX_MVP_LEVEL` in `ruleset_v1.py`).

**Combat stack (boundaries):** positioning/range (`combat_positioning.py`,
`combat_range.py`), action economy (`combat_action_economy.py`), reactions/OA
(`combat_reactions.py`), class features (`class_features.py`). Race traits include
a Darkvision **60 ft data contract** for Elf/Dwarf — **no** full lighting exploration
mechanic. **Uncanny Dodge** is granted as a flag and exposed in the combat UI, but
`intent.py` / `_resolve_class_feature` currently lack a matching resolver (**UI/engine
mismatch** — do not document as working).

## Spellcasting

The engine has class-specific spell lists and current/maximum slots. Cantrips use no
slot. Modeled effects include (non-exhaustive): Fire Bolt, Eldritch Blast, Sacred Flame,
Vicious Mockery (next-attack disadvantage flagged only), Magic Missile, Burning Hands,
Shield (reaction), Cure Wounds, Healing Word (main action in this MVP), Bless, Shield of
Faith, Mage Armor, Scorching Ray, Fireball, combat-escape Misty Step, and Invisibility
(flag only; no attack modifier). See `MODELED_SPELL_EFFECTS` in `spells.py`.

Casting is routed only through `intent.kind == cast_spell`. Other recognized spells are
honest no-ops: the engine reports that the effect is not modeled and does not consume
a slot. AoE/saves still resolve against **one** combatant in the current duel model.

See `app/engine/service.py`, `app/engine/spells.py`, `tests/test_intent.py`,
`tests/test_chapter_one.py`, `tests/test_ruleset_v1.py`, and `tests/test_engine.py`.
Canonical status: [REPO_STATUS_CURRENT.md](./REPO_STATUS_CURRENT.md).
