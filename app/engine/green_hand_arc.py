"""Green Hand / Moonbroken Landing — first post–Chapter One adventure beat.

Reuses existing travel, skill checks, combat spawn, quest flags, and campaign facts.
Chapter One moral residue changes DCs and copy; no parallel engine.
"""

from __future__ import annotations

import re
from typing import TYPE_CHECKING

from .encounters import build_monster, monster_template_key
from .models import CharacterState, TurnResult

if TYPE_CHECKING:
    from .service import GameEngine

LANDING = "The Moonbroken Landing"
MARKET = "The Goblin Market"
SHRINE = "The Shrine of the Forgotten"

FLAG_QUEST_ACCEPTED = "green_hand_quest_accepted"
FLAG_QUEST_COMPLETE = "green_hand_quest_complete"
FLAG_LANDING_SURVEYED = "moonbroken_landing_surveyed"
FLAG_TOLL_PERSUADED = "green_hand_toll_persuaded"
FLAG_TOLL_PAID = "green_hand_toll_paid"
FLAG_TOLL_FOUGHT = "green_hand_toll_fought"
FLAG_TOLL_BRIBE_OFFERED = "green_hand_toll_bribe_seen"

TOLL_GOLD_GP = 8
PERSUASION_DC_BASE = 14
PERSUASION_DC_MERCY = 11  # helped wounded bandit
PERSUASION_DC_HARD = 16  # abandoned vault prisoner


def green_hand_quest_active(flags: dict) -> bool:
    return bool(flags.get(FLAG_QUEST_ACCEPTED) and not flags.get(FLAG_QUEST_COMPLETE))


def green_hand_toll_cleared(flags: dict) -> bool:
    return bool(
        flags.get(FLAG_TOLL_PERSUADED)
        or flags.get(FLAG_TOLL_PAID)
        or flags.get(FLAG_TOLL_FOUGHT)
    )


def persuasion_dc(flags: dict) -> int:
    if flags.get("mc_helped_wounded_bandit"):
        return PERSUASION_DC_MERCY
    if flags.get("mc_abandoned_prisoner"):
        return PERSUASION_DC_HARD
    return PERSUASION_DC_BASE


def landing_travel_unlocked(flags: dict) -> bool:
    """Landing opens after the Chapter One coda report to Caldus."""
    return bool(flags.get("caldus_warden_victory_reported"))


def _folded(action: str) -> str:
    return re.sub(r"\s+", " ", (action or "").casefold()).strip()


def try_accept_green_hand_quest(
    character: CharacterState, action: str
) -> TurnResult | None:
    """Caldus at the shrine names the Green Hand toll after the Warden report."""
    flags = character.quest_flags
    if character.location != SHRINE or character.in_combat:
        return None
    if not flags.get("caldus_warden_victory_reported"):
        return None
    if flags.get(FLAG_QUEST_ACCEPTED) or flags.get(FLAG_QUEST_COMPLETE):
        return None
    folded = _folded(action)
    if not re.search(
        r"\b(green\s*hand|moonbroken|false\s*toll|toll\s*road|landing)\b",
        folded,
    ):
        if not (
            "caldus" in folded
            and re.search(r"\b(ask|talk|speak|what\s+next|another|quest)\b", folded)
        ):
            return None
        # "talk to Caldus about what stirs" / "ask Caldus about the green hand"
        if not re.search(
            r"\b(stir|green|hand|moon|toll|next|continue|landing)\b", folded
        ):
            return None

    flags[FLAG_QUEST_ACCEPTED] = True
    events = [
        "Caldus lowers his voice: the Green Hand's fence road still rings false tolls "
        "at the Moonbroken Landing beyond the Goblin Market.",
        "He asks you to end that racket — persuade the collector, pay him off, or break his hold — "
        "before pilgrims mistake those bells for the shrine's again.",
        "Quest accepted: silence the false tolls at the Moonbroken Landing.",
    ]
    if flags.get("green_hand_lore") or flags.get("mc_helped_wounded_bandit"):
        events.append(
            "He adds that your earlier path through the underworld already brushes the Green Hand's brand — "
            "use what you learned."
        )
    return TurnResult(action, events, True, costs_adventure_mana=False)


def try_survey_moonbroken_landing(
    character: CharacterState, action: str
) -> TurnResult | None:
    if character.location != LANDING or character.in_combat:
        return None
    folded = _folded(action)
    if not re.search(
        r"\b(survey|look\s+around|inspect|search|examine|prohlédni|prozkoumej)\b",
        folded,
    ):
        return None
    flags = character.quest_flags
    if flags.get(FLAG_LANDING_SURVEYED):
        return TurnResult(
            action,
            [
                "You already mapped the landing: a crooked pier, green-hand chalk, "
                "and a toll rope strung with cracked shrine bells."
            ],
            False,
            costs_adventure_mana=False,
        )
    flags[FLAG_LANDING_SURVEYED] = True
    events = [
        "Broken moon tokens glitter in the silt. A rope of cracked bells bars the pier — "
        "a false toll, ringing for the Green Hand, not the shrine.",
        "A fence named Rell watches from a shuttered booth, weighing whether you are buyer or blade.",
    ]
    if flags.get("mc_took_altar_gold") and not flags.get("mc_altar_coins_washed"):
        events.append(
            "Rell's eyes flick to your purse — pilgrim-marked heat still clings to altar gold."
        )
    return TurnResult(action, events, True, costs_adventure_mana=False)


def try_persuade_green_hand_toll(
    engine: GameEngine, character: CharacterState, action: str
) -> TurnResult | None:
    if character.location != LANDING or character.in_combat:
        return None
    if not green_hand_quest_active(character.quest_flags):
        return None
    if green_hand_toll_cleared(character.quest_flags):
        return None
    folded = _folded(action)
    if not re.search(
        r"\b(persuade|convince|talk\s+(?:to\s+)?rell|negotiate|reason|"
        r"přesvědč|presvedc|mluv)\b",
        folded,
    ):
        return None

    flags = character.quest_flags
    dc = persuasion_dc(flags)
    check, success, lucky = engine.skill_check(character, "Persuasion", dc)
    skill_facts = {
        "skill": "Persuasion",
        "dc": dc,
        "total": check.total,
        "success": success,
        "challenge_id": "green_hand_toll_persuade",
    }
    if success:
        flags[FLAG_TOLL_PERSUADED] = True
        flags[FLAG_QUEST_COMPLETE] = True
        events = [
            f"Persuasion check: {check.total} vs DC {dc} — success.{lucky}",
            "Rell cuts the toll rope. The cracked bells fall silent.",
            "The Green Hand will hear that this road answers to the shrine's quiet now — quest complete.",
        ]
        if flags.get("mc_helped_wounded_bandit"):
            events.insert(
                1,
                "Your mercy at the bandit camp opens Rell's ear — the collector stands down without a fight.",
            )
        return TurnResult(
            action, events, True, save_facts={"skill": skill_facts}, costs_adventure_mana=False
        )
    events = [
        f"Persuasion check: {check.total} vs DC {dc} — failure.{lucky}",
        "Rell sneers: pay the toll in gold, or cut the rope with steel.",
    ]
    flags[FLAG_TOLL_BRIBE_OFFERED] = True
    return TurnResult(
        action, events, True, save_facts={"skill": skill_facts}, costs_adventure_mana=False
    )


def try_pay_green_hand_toll(character: CharacterState, action: str) -> TurnResult | None:
    if character.location != LANDING or character.in_combat:
        return None
    if not green_hand_quest_active(character.quest_flags):
        return None
    if green_hand_toll_cleared(character.quest_flags):
        return None
    folded = _folded(action)
    if not re.search(r"\b(pay|bribe|buy\s+(?:off|the\s+toll)|zapla[tť]|gold)\b", folded):
        return None
    flags = character.quest_flags
    gold = int(getattr(character, "gold", 0) or 0)
    if gold < TOLL_GOLD_GP:
        return TurnResult(
            action,
            [f"You need {TOLL_GOLD_GP} gp to buy the toll silence — you have {gold} gp."],
            False,
            costs_adventure_mana=False,
        )
    character.gold = gold - TOLL_GOLD_GP
    flags[FLAG_TOLL_PAID] = True
    flags[FLAG_QUEST_COMPLETE] = True
    return TurnResult(
        action,
        [
            f"You count out {TOLL_GOLD_GP} gp. Rell pockets the coin and drops the bell rope.",
            "The false toll ends in quiet — bought, not broken. Quest complete.",
        ],
        True,
        costs_adventure_mana=False,
    )


def try_fight_green_hand_toll(
    character: CharacterState, action: str
) -> tuple[TurnResult, object | None] | None:
    if character.location != LANDING or character.in_combat:
        return None
    if not green_hand_quest_active(character.quest_flags):
        return None
    if green_hand_toll_cleared(character.quest_flags):
        return None
    folded = _folded(action)
    if not re.search(
        r"\b(attack|fight|cut\s+the\s+(?:rope|toll)|strike|assault|"
        r"zaútoč|zautoc|bojuj|prořízni)\b",
        folded,
    ):
        return None

    flags = character.quest_flags
    flags[FLAG_TOLL_FOUGHT] = True
    # Completion lands when the fight ends — mark intent; service_progression may also set.
    # For deterministic playtests without full combat, set complete on spawn of fight win path
    # via on_combat_end hook if present; otherwise complete when player wins.
    monster = build_monster(character.difficulty, "bandit")
    character.in_combat = True
    character.combat_turn = "player"
    character.combat_round = 0
    character.exploration_cooldown = 1
    from .class_features import mark_player_turn_start
    from .combat_positioning import ensure_encounter_distance

    mark_player_turn_start(character)
    open_lines = ensure_encounter_distance(character, monster_template_key(monster))
    events = [
        "You cut for the toll rope — Rell's hired blade steps in!",
        f"An enemy appears: {monster.name} ({monster.hp} HP).",
        "The creature has not attacked yet. Choose your next action.",
        *open_lines,
    ]
    return (
        TurnResult(action, events, True, costs_adventure_mana=False),
        monster,
    )


def note_green_hand_toll_fight_victory(character: CharacterState) -> list[str]:
    """Call when a Moonbroken Landing combat ends with the hero victorious."""
    flags = character.quest_flags
    if character.location != LANDING:
        return []
    if not flags.get(FLAG_TOLL_FOUGHT) or flags.get(FLAG_QUEST_COMPLETE):
        return []
    if not green_hand_quest_active(flags) and not flags.get(FLAG_TOLL_FOUGHT):
        return []
    flags[FLAG_QUEST_COMPLETE] = True
    return [
        "The hired blade falls. You sever the false toll rope — the cracked bells go quiet.",
        "Quest complete: the Moonbroken Landing no longer rings for the Green Hand.",
    ]


def try_green_hand_arc(
    engine: GameEngine, character: CharacterState, action: str, monster
):
    """Router entry — returns (TurnResult, monster) or None."""
    accept = try_accept_green_hand_quest(character, action)
    if accept is not None:
        return accept, monster

    survey = try_survey_moonbroken_landing(character, action)
    if survey is not None:
        return survey, monster

    persuade = try_persuade_green_hand_toll(engine, character, action)
    if persuade is not None:
        return persuade, monster

    pay = try_pay_green_hand_toll(character, action)
    if pay is not None:
        return pay, monster

    fight = try_fight_green_hand_toll(character, action)
    if fight is not None:
        return fight

    return None
