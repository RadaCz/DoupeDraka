"""Green Hand campaign coda — lasting consequences, not another smuggler beat.

After the river silt crate, Caldus closes the brass war. Quiet vs steel paths
rewrite Nib heat, shrine standing, and a real reward — then the road opens to
a different conflict (Echo Ward), not more ledgers.
"""

from __future__ import annotations

import re
from typing import TYPE_CHECKING

from .chapter_one_progression import grant_idempotent_story_xp
from .models import CharacterState, TurnResult
from .story_beat_common import fold_action

if TYPE_CHECKING:
    from .service import GameEngine

SHRINE = "The Shrine of the Forgotten"
FLAG_RIVER_COMPLETE = "river_brass_scavenge_complete"
FLAG_CODA_READY = "green_hand_coda_ready"
FLAG_CAMPAIGN_COMPLETE = "green_hand_campaign_complete"
FLAG_STORY_XP = "story_xp_green_hand_campaign_coda_awarded"
FLAG_ECHO_WARD_OFFERED = "echo_ward_quest_offered"

CODA_XP = 75
QUIET_BOUNTY_GP = 20
STEEL_BOUNTY_GP = 12
MIXED_BOUNTY_GP = 16


def _folded(action: str) -> str:
    return fold_action(action)


def quiet_path_score(flags: dict) -> int:
    score = 0
    for flag in (
        "green_hand_toll_persuaded",
        "green_hand_toll_paid",
        "green_hand_vex_persuaded",
        "green_hand_vex_bought_off",
        "green_hand_vex_exposed",
        "broken_moon_sera_persuaded",
        "broken_moon_sera_bought",
        "broken_moon_sera_exposed",
        "green_hand_camp_fallout_deal",
        "green_hand_camp_fallout_paid",
        "river_brass_scavenge_deal",
        "river_brass_scavenge_paid",
        "river_brass_scavenge_recovered",
    ):
        if flags.get(flag):
            score += 1
    return score


def steel_path_score(flags: dict) -> int:
    score = 0
    for flag in (
        "green_hand_toll_fought",
        "green_hand_vex_defeated",
        "broken_moon_sera_defeated",
        "green_hand_camp_fallout_fought",
        "river_brass_scavenge_fought",
        "soft_ledger_cut_heat",
    ):
        if flags.get(flag):
            score += 1
    return score


def note_coda_ready_after_river(character: CharacterState) -> list[str]:
    flags = character.quest_flags
    if flags.get(FLAG_CODA_READY) or flags.get(FLAG_CAMPAIGN_COMPLETE):
        return []
    if not flags.get(FLAG_RIVER_COMPLETE):
        return []
    flags[FLAG_CODA_READY] = True
    from app.campaign_facts import record_fact_for_quest_flag

    record_fact_for_quest_flag(character, FLAG_CODA_READY)
    return [
        "The Green Hand brass road is broken from landing to river — "
        "Caldus at the Shrine of the Forgotten will close this war with real consequences.",
        "Objective: return to Caldus. How you settled tolls, yard, pier, camp, and river shapes the shrine's judgment.",
    ]


def _apply_lasting_consequences(character: CharacterState) -> list[str]:
    """Rewrite standing flags — not another pay/fight beat."""
    flags = character.quest_flags
    quiet = quiet_path_score(flags)
    steel = steel_path_score(flags)
    events: list[str] = []

    # Clear transient Green Hand market toggles; set lasting residue.
    if steel > quiet:
        flags["green_hand_lasting_steel_heat"] = True
        flags.pop("green_hand_lasting_quiet_favor", None)
        bounty = STEEL_BOUNTY_GP
        events.append(
            "Caldus counts the steel on your road with a hard eye — "
            "Nib will keep Green Hand heat on your purse, and camp runners will remember the blood."
        )
    elif quiet > steel:
        flags["green_hand_lasting_quiet_favor"] = True
        flags.pop("green_hand_lasting_steel_heat", None)
        bounty = QUIET_BOUNTY_GP
        events.append(
            "Caldus breathes easier — words and coin broke the brass road more often than steel. "
            "Nib softens; the shrine names you a quiet hand."
        )
    else:
        flags["green_hand_lasting_mixed_standing"] = True
        bounty = MIXED_BOUNTY_GP
        events.append(
            "Caldus weighs a mixed ledger — some quiet, some steel. "
            "The market stays wary; the shrine still pays a fair bounty."
        )

    character.gold = int(getattr(character, "gold", 0) or 0) + bounty
    events.append(f"Caldus pays a shrine bounty of {bounty} gp for ending the Green Hand brass war.")

    inv = list(character.inventory or [])
    if not any("healing potion" in str(i).casefold() for i in inv):
        inv.append("Healing potion")
        character.inventory = inv
        events.append(
            "He presses a pilgrim healing draught into your pack — "
            "not brass scrap, but a tool for the road ahead."
        )

    flags[FLAG_ECHO_WARD_OFFERED] = True
    events.append(
        "Then his voice changes. The bell you returned hums wrong at night — "
        "an Echo Ward stirs in the Forgotten Crypt, fed by desecrated shrine brass. "
        "That is not Green Hand coin-work. Ask him about the Echo Ward when you are ready."
    )
    return events


def try_green_hand_coda(engine: "GameEngine", character: CharacterState, action: str):
    if character.location != SHRINE or character.in_combat:
        return None
    flags = character.quest_flags
    if not flags.get(FLAG_CODA_READY) or flags.get(FLAG_CAMPAIGN_COMPLETE):
        return None
    folded = _folded(action)
    if not (
        "caldus" in folded
        or re.search(
            r"\b(green\s*hand|brass\s+war|campaign|coda|close|report|finish|end)\b",
            folded,
        )
    ):
        return None
    if re.search(r"\b(echo\s*ward|crypt)\b", folded) and not re.search(
        r"\b(green\s*hand|brass|finish|close|report)\b", folded
    ):
        return None

    flags[FLAG_CAMPAIGN_COMPLETE] = True
    from app.campaign_facts import record_fact_for_quest_flag

    record_fact_for_quest_flag(character, FLAG_CAMPAIGN_COMPLETE)
    events = [
        "Caldus listens to the whole brass road — landing, ledger, yard, pier, camp, and river.",
        "The Green Hand war ends here. No more false tolls, no more shrine brass under broken moons.",
    ]
    events.extend(_apply_lasting_consequences(character))
    xp_events, _, _ = grant_idempotent_story_xp(
        character,
        CODA_XP,
        FLAG_STORY_XP,
        engine._level_up,
        f"You gain {CODA_XP} XP for closing the Green Hand campaign.",
    )
    events.extend(xp_events)
    return TurnResult(action, events, True, costs_adventure_mana=False), None
