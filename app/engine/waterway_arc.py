"""DM-4.2 — Corridor stalker + alternative Underground River crossings."""

from __future__ import annotations

import re
from typing import TYPE_CHECKING

from .chapter_one_prep import ECHO_SHARD_LABEL
from .combat_effects import SaveEffectDefinition, resolve_save_effect
from .discoveries import (
    FLAG_RIVER_CHAIN_GUIDANCE_RETRY_USED,
    FLAG_RIVER_CHAIN_SECURED,
    FLAG_RIVER_CHAIN_SLIPPED,
    clue_flag,
    location_slug,
)
from .equipment import sync_item_instances
from .models import CharacterState, TurnResult

if TYPE_CHECKING:
    from .service import GameEngine

# --- Corridor stalker (D7) ---
FLAG_STALKER_TRAIL_FOUND = "stalker_trail_found"
FLAG_CORRIDOR_STALKER_SPOOKED = "corridor_stalker_spooked"
COMBAT_FLAG_STALKER_SPOOK_DISADV = "stalker_spook_attack_disadvantage"
STALKER_SAVE_DC = 13
STALKER_DAMAGE_DICE = "1d4"

CORRIDOR_STALKER_HAZARD = SaveEffectDefinition(
    ability="dexterity",
    dc=STALKER_SAVE_DC,
    damage_dice=STALKER_DAMAGE_DICE,
    damage_bonus=0,
    on_fail="full",
    on_success="none",
    source="hazard",
    source_id="corridor_waterway_stalker",
    context_en="Something heavy moves in the flooded dark — dodge the lash of water!",
    outcome_success_en=(
        "You sidestep the surge and catch a wet silhouette racing toward the shrine doors."
    ),
    outcome_fail_en="Icy spray and a thrashing shape clip you as you flinch back.",
)


def stalker_challenge_dc(flags: dict) -> int:
    """Folk Hero Mara bond softens the waterway stalker check (DEX save or Perception)."""
    dc = STALKER_SAVE_DC
    if flags.get("folk_hero_mara_bond"):
        dc = max(8, STALKER_SAVE_DC - 2)
    return dc


def _with_stalker_dc(definition: SaveEffectDefinition, dc: int) -> SaveEffectDefinition:
    if dc == definition.dc:
        return definition
    return SaveEffectDefinition(
        ability=definition.ability,
        dc=dc,
        damage_dice=definition.damage_dice,
        damage_bonus=definition.damage_bonus,
        on_fail=definition.on_fail,
        on_success=definition.on_success,
        source=definition.source,
        source_id=definition.source_id,
        context_en=definition.context_en,
        outcome_success_en=definition.outcome_success_en,
        outcome_fail_en=definition.outcome_fail_en,
        on_fail_condition=definition.on_fail_condition,
        save_tags=definition.save_tags,
        damage_type=definition.damage_type,
    )

# --- River alternatives ---
FLAG_RIVER_ACROBATICS_CROSSED = "river_acrobatics_crossed"
FLAG_RIVER_ACROBATICS_SLIPPED = "river_acrobatics_slipped"
FLAG_RIVER_SHARD_PARTED = "river_shard_parted"
RIVER_ACROBATICS_DC = 14
RIVER_ACROBATICS_FAIL_DAMAGE = "1d6"


def river_approach_dc(flags: dict, base: int) -> int:
    """Hermit revelation or Mara pilgrim-pier tip softens Athletics / Acrobatics ferry approaches."""
    dc = base
    if flags.get("hermit_river_revelation"):
        dc = max(8, dc - 2)
    if flags.get("mara_pilgrim_pier_tip"):
        dc = max(8, dc - 2)
    return dc


def _fold(action: str) -> str:
    return re.sub(r"\s+", " ", action.casefold()).strip()


def river_crossing_complete(flags: dict) -> bool:
    """Any successful Underground River approach (Athletics / Acrobatics / Echo shard)."""
    return bool(
        flags.get(FLAG_RIVER_CHAIN_SECURED)
        or flags.get(FLAG_RIVER_ACROBATICS_CROSSED)
        or flags.get(FLAG_RIVER_SHARD_PARTED)
    )


def stalker_challenge_resolved(flags: dict) -> bool:
    return bool(flags.get(FLAG_STALKER_TRAIL_FOUND) or flags.get(FLAG_CORRIDOR_STALKER_SPOOKED))


FLAG_SILT_HEART_NAMED = "waterway_silt_heart_named"


def _has_echo_shard(character: CharacterState) -> bool:
    return any(item.casefold() == ECHO_SHARD_LABEL.casefold() for item in character.inventory)


def _consume_echo_shard(character: CharacterState) -> bool:
    for item in list(character.inventory):
        if item.casefold() == ECHO_SHARD_LABEL.casefold():
            character.inventory.remove(item)
            sync_item_instances(character)
            return True
    return False


def knows_light(character: CharacterState) -> bool:
    spells = {str(s).casefold() for s in (character.known_spells or [])}
    spells.update(str(s).casefold() for s in (character.prepared_spells or []))
    return "light" in spells


def try_corridor_stalker(
    engine: GameEngine,
    character: CharacterState,
    action: str,
) -> TurnResult | None:
    """One-time DEX save after Mara's waterway warning — no unrelated combat.

    Wizards (and anyone who knows Light) may instead cast Light and roll Perception
    with advantage: success marks the shrine trail; failure rattles without the spray damage.
    """
    if character.in_combat or character.location != "The Sunken Corridor":
        return None
    folded = _fold(action)
    stalkerish = any(
        token in folded
        for token in (
            "stalker",
            "disturbance",
            "follow the water",
            "listen for",
            "face the waterway",
            "waterway stalker",
            "flooded stalker",
            "something follows",
            "reveal the waterway",
            "stopovat",
            "sleduj stín",
            "sleduj stin",
            "naslouchej stopě",
            "naslouchej stope",
            "pronásledovatel",
            "pronasledovatel",
        )
    )
    if not stalkerish:
        return None

    flags = character.quest_flags
    if not (flags.get("mara_warned") or flags.get("heard_waterway_danger")):
        return TurnResult(
            action,
            [
                "You hear only the usual drip — without Mara's warning you would not know "
                "what to listen for in this flood."
            ],
            False,
            costs_adventure_mana=False,
        )

    if stalker_challenge_resolved(flags):
        if flags.get(FLAG_STALKER_TRAIL_FOUND):
            line = (
                "You already marked the stalker's wet trail toward the shrine — "
                "it will not show itself the same way twice."
            )
        else:
            line = (
                "The flooded stalker already struck and fled. "
                "Your nerves remember it; the corridor stays quiet for now."
            )
        return TurnResult(action, [line], False, costs_adventure_mana=False)

    from app.campaign_facts import record_fact_for_quest_flag

    stalker_dc = stalker_challenge_dc(flags)
    bond_note = (
        " (Mara's bond — wet stones she showed you ease the dodge)"
        if flags.get("folk_hero_mara_bond")
        else ""
    )

    wants_light = knows_light(character) and any(
        token in folded for token in ("light", "světlo", "svetlo", "cast light")
    )
    if wants_light:
        # Existing Light contract: next Perception check has advantage, then the flag clears.
        character.quest_flags["light_perception_ready"] = True
        prelude = [
            "Light: you touch a wet stone and bright light floods the flooded corridor. "
            "Your next Perception check has advantage."
        ]
        roll, success, detail = engine.skill_check(character, "Perception", stalker_dc)
        skill_facts = {
            "skill": "Perception",
            "dc": stalker_dc,
            "total": roll.total,
            "success": success,
            "challenge_id": "corridor_stalker_light",
        }
        if success:
            flags[FLAG_STALKER_TRAIL_FOUND] = True
            flags["shrine_trail_noted"] = True
            record_fact_for_quest_flag(character, FLAG_STALKER_TRAIL_FOUND)
            return TurnResult(
                action,
                [
                    *prelude,
                    f"Perception check {roll.total} vs DC {stalker_dc} — success.{detail}{bond_note}",
                    "In the bright light, claw-wet prints race toward the Shrine of the Forgotten — "
                    "you can follow that disturbance to the shrine doors.",
                    "Mara will want to know you faced what follows the water.",
                ],
                True,
                save_facts={"skill": skill_facts},
                costs_adventure_mana=False,
            )
        flags[FLAG_CORRIDOR_STALKER_SPOOKED] = True
        record_fact_for_quest_flag(character, FLAG_CORRIDOR_STALKER_SPOOKED)
        return TurnResult(
            action,
            [
                *prelude,
                f"Perception check {roll.total} vs DC {stalker_dc} — failure.{detail}{bond_note}",
                "Even lit, the shape slips under black water before you pin its trail. "
                "You are rattled — the next time a random threat springs in this corridor, "
                "your first strike will be at disadvantage.",
            ],
            True,
            save_facts={"skill": skill_facts},
            costs_adventure_mana=False,
        )

    hazard = _with_stalker_dc(CORRIDOR_STALKER_HAZARD, stalker_dc)
    result, damage, events = resolve_save_effect(engine, character, hazard)
    if bond_note and events:
        # Annotate the save summary line so the bond is visible in Action Outcome.
        events[0] = f"{events[0]}{bond_note}"
    save_facts = {
        "save": result.to_facts(),
        "damage": damage,
        "hazard_id": hazard.source_id,
    }

    if result.success:
        flags[FLAG_STALKER_TRAIL_FOUND] = True
        flags["shrine_trail_noted"] = True
        record_fact_for_quest_flag(character, FLAG_STALKER_TRAIL_FOUND)
        events.append(
            "Fresh claw-wet prints race toward the Shrine of the Forgotten — "
            "you can follow that disturbance to the shrine doors."
        )
        events.append("Mara will want to know you faced what follows the water.")
        return TurnResult(
            action,
            events,
            True,
            save_facts=save_facts,
            costs_adventure_mana=False,
        )

    flags[FLAG_CORRIDOR_STALKER_SPOOKED] = True
    record_fact_for_quest_flag(character, FLAG_CORRIDOR_STALKER_SPOOKED)
    events.append(
        "The shape vanishes into the black water. You are rattled — the next time a "
        "random threat springs in this corridor, your first strike will be at disadvantage."
    )
    return TurnResult(
        action,
        events,
        True,
        save_facts=save_facts,
        costs_adventure_mana=False,
    )


def consume_corridor_stalker_spook_on_encounter(character: CharacterState) -> str | None:
    """Apply one-attack disadv on the next corridor random encounter after a stalker fail.

    Keeps ``corridor_stalker_spooked`` as the persistent historical outcome (chips/Mara/memory).
    ``_corridor_stalker_spook_consumed`` bounds the combat effect to a single encounter start.
    """
    if character.location != "The Sunken Corridor":
        return None
    flags = character.quest_flags
    if not flags.get(FLAG_CORRIDOR_STALKER_SPOOKED):
        return None
    if flags.get("_corridor_stalker_spook_consumed"):
        return None
    flags["_corridor_stalker_spook_consumed"] = True
    character.combat_flags[COMBAT_FLAG_STALKER_SPOOK_DISADV] = True
    return (
        "Still rattled from the corridor stalker, you fight with disadvantage on your first strike."
    )


def try_river_acrobatics_cross(
    engine: GameEngine,
    character: CharacterState,
    action: str,
) -> TurnResult | None:
    """Acrobatics DC 14 — carefully balance along the broken ferry chain."""
    if character.in_combat or character.location != "The Underground River":
        return None
    folded = _fold(action)
    balancing = any(
        token in folded
        for token in (
            "balance",
            "acrobatic",
            "walk the chain",
            "carefully cross",
            "dexterous",
            "edge along",
            "přehoup",
            "prehoup",
            "balanc",
            "opatrně přej",
            "opatrne prej",
            "po řetězu",
            "po retezu",
        )
    )
    # Avoid colliding with Athletics "secure/lash/tie".
    if not balancing:
        return None
    if any(token in folded for token in ("secure", "lash", "tie ", "zajist", "připev", "pripev")):
        return None

    flags = character.quest_flags
    slug = location_slug("The Underground River")
    if not flags.get(clue_flag(slug)):
        return None
    if flags.get(FLAG_RIVER_ACROBATICS_CROSSED) or river_crossing_complete(flags):
        if flags.get(FLAG_RIVER_ACROBATICS_CROSSED):
            msg = "You already balanced across the ferry chain — the crypt route is open to you."
        else:
            msg = "The crossing is already yours; another balance attempt will not change it."
        return TurnResult(action, [msg], False, costs_adventure_mana=False)

    from app.campaign_facts import record_fact_for_quest_flag
    from .cellar_passage import knows_guidance
    from .concentration import EFFECT_GUIDANCE, start_concentration

    guidance_prelude: list[str] = []
    wants_guidance = any(
        token in folded for token in ("guidance", "vedení", "vedeni", "boží vedení", "bozi vedeni")
    )
    if wants_guidance and not knows_guidance(character):
        return TurnResult(action, ["You do not know Guidance — try crossing without the spell or use another approach."], False, costs_adventure_mana=False)
    if wants_guidance:
        guidance_roll = engine.roll("1d4", 0).total
        guidance_prelude = start_concentration(
            character,
            spell_name="Guidance",
            effect=EFFECT_GUIDANCE,
            bless_roll=guidance_roll,
        )

    river_dc = river_approach_dc(flags, RIVER_ACROBATICS_DC)
    hermit_note = (
        " (hermit insight — the broken chain's telltale grip)"
        if flags.get("hermit_river_revelation")
        else ""
    )
    roll, success, detail = engine.skill_check(character, "Acrobatics", river_dc)
    if success:
        flags[FLAG_RIVER_ACROBATICS_CROSSED] = True
        record_fact_for_quest_flag(character, FLAG_RIVER_ACROBATICS_CROSSED)
        return TurnResult(
            action,
            [
                *guidance_prelude,
                f"Acrobatics check {roll.total} vs DC {river_dc} — success.{detail}{hermit_note}",
                "You edge along the slick links and reach the far stones without lashing the ferry down.",
                "The crypt side is reachable — Mara will recognize a careful crossing when she sees you dry.",
            ],
            True,
            costs_adventure_mana=False,
        )

    first_slip = not flags.get(FLAG_RIVER_ACROBATICS_SLIPPED)
    events = [
        *guidance_prelude,
        f"Acrobatics check {roll.total} vs DC {river_dc} — failure.{detail}{hermit_note}",
    ]
    damage = engine.roll(RIVER_ACROBATICS_FAIL_DAMAGE).total
    character.hp = max(0, character.hp - damage)
    events.append(
        f"You slip into the current and slam against the stones. You take {damage} damage. "
        f"Your HP: {character.hp}/{character.max_hp}."
    )
    if first_slip:
        flags[FLAG_RIVER_ACROBATICS_SLIPPED] = True
        record_fact_for_quest_flag(character, FLAG_RIVER_ACROBATICS_SLIPPED)
    has_echo_shard = any(item.casefold() == ECHO_SHARD_LABEL.casefold() for item in character.inventory)
    if not flags.get(FLAG_RIVER_CHAIN_SLIPPED):
        next_options = (
            "You can retry the balance (each slip deals 1d6 damage) or secure the chain with Athletics."
        )
    elif knows_guidance(character) and not flags.get(FLAG_RIVER_CHAIN_GUIDANCE_RETRY_USED):
        next_options = "Retry the balance (each slip deals 1d6 damage) or use your one Guidance retry."
    elif has_echo_shard:
        next_options = "Retry the balance (each slip deals 1d6 damage) or spend an Echo shard."
    else:
        next_options = "You can retry the balance; each slip deals 1d6 damage."
    events.append(f"You haul yourself back to the near bank. {next_options}")
    if character.hp == 0:
        events.extend(engine._recover_from_combat_defeat(character))  # type: ignore[attr-defined]
    return TurnResult(
        action,
        events,
        first_slip or damage > 0,
        costs_adventure_mana=False,
    )


def try_river_echo_shard(
    character: CharacterState,
    action: str,
) -> TurnResult | None:
    """Echo shard parts the black water once — consumes the shard (same as vault use)."""
    if character.in_combat or character.location != "The Underground River":
        return None
    folded = _fold(action)
    has_shard_word = any(
        token in folded for token in ("echo shard", "shard", "ozvěn", "ozven", "střep", "strep")
    )
    parting = "part" in folded and ("water" in folded or "vod" in folded or "river" in folded)
    using = any(
        verb in folded
        for verb in ("use", "hold", "resonate", "press", "použij", "pouzij", "vyslechn", "přilož", "priloz")
    )
    if not has_shard_word:
        return None
    if not (using or parting or "resonate" in folded):
        return None
    from .intent import keyword_family_refused

    if keyword_family_refused(folded, "shard"):
        return None

    flags = character.quest_flags
    slug = location_slug("The Underground River")
    if not flags.get(clue_flag(slug)):
        return None

    if flags.get(FLAG_RIVER_SHARD_PARTED):
        return TurnResult(
            action,
            ["The shard's resonance already parted this stretch — the insight is spent."],
            False,
            costs_adventure_mana=False,
        )
    if river_crossing_complete(flags) and not flags.get(FLAG_RIVER_SHARD_PARTED):
        return TurnResult(
            action,
            ["The crossing is already open; the echo shard is not needed here."],
            False,
            costs_adventure_mana=False,
        )
    if not _has_echo_shard(character):
        return TurnResult(
            action,
            ["You need an Echo shard in your pack to resonate with the black water."],
            False,
            costs_adventure_mana=False,
        )

    from app.campaign_facts import record_fact_for_quest_flag

    if not _consume_echo_shard(character):
        return TurnResult(
            action,
            ["You need an Echo shard in your pack to resonate with the black water."],
            False,
            costs_adventure_mana=False,
        )

    flags[FLAG_RIVER_SHARD_PARTED] = True
    record_fact_for_quest_flag(character, FLAG_RIVER_SHARD_PARTED)
    return TurnResult(
        action,
        [
            "You press the Echo shard to the ferry links. The water shudders aside in a brief corridor of silence.",
            "The Echo shard crumbles to dust — spent on the crossing rather than the vault's bells.",
            "The crypt side stands clear. Mara will hear how you parted the current.",
        ],
        True,
        costs_adventure_mana=False,
    )
