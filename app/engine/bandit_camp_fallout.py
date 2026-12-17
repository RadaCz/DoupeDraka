"""Bandit Camp fallout after Broken Moon Wharf — Green Hand collapse hits the tents.

Mercy, altar heat, and how Sera fell change DCs, gold, and whether the camp ambushes.
"""

from __future__ import annotations

import re
from typing import TYPE_CHECKING

from .chapter_one_progression import grant_idempotent_story_xp
from .encounters import build_monster, monster_template_key
from .models import CharacterState, TurnResult
from .srd_chapter_one_facts import FLAG_MC_HELPED_BANDIT

if TYPE_CHECKING:
    from .service import GameEngine

CAMP = "The Bandit Camp"
MARKET = "The Goblin Market"

FLAG_WHARF_COMPLETE = "broken_moon_wharf_complete"
FLAG_FALLOUT_KNOWN = "green_hand_camp_fallout_known"
FLAG_FALLOUT_COMPLETE = "green_hand_camp_fallout_complete"
FLAG_FALLOUT_DEAL_FAILED = "green_hand_camp_fallout_deal_failed"
FLAG_FALLOUT_DEAL = "green_hand_camp_fallout_deal"
FLAG_FALLOUT_PAID = "green_hand_camp_fallout_paid"
FLAG_FALLOUT_FOUGHT = "green_hand_camp_fallout_fought"
FLAG_FALLOUT_FIGHT_ENGAGED = "green_hand_camp_fallout_fight_engaged"
FLAG_FALLOUT_AMBUSH_DONE = "green_hand_camp_fallout_ambush_done"
FLAG_STORY_XP = "story_xp_green_hand_camp_fallout_awarded"

SECOND_TEMPLATE = "bandit"
FALLOUT_XP = 40
PAYOFF_BASE = 12
PAYOFF_MERCY = 6
PAYOFF_HEAT = 18
DEAL_GOLD = 10


def _folded(action: str) -> str:
    return " ".join((action or "").casefold().split())


def fallout_resolved(flags: dict) -> bool:
    return bool(
        flags.get(FLAG_FALLOUT_DEAL)
        or flags.get(FLAG_FALLOUT_PAID)
        or flags.get(FLAG_FALLOUT_FOUGHT)
        or flags.get(FLAG_FALLOUT_COMPLETE)
    )


def persuade_fallout_dc(flags: dict) -> int:
    dc = 13
    if flags.get(FLAG_MC_HELPED_BANDIT):
        dc -= 3
    if flags.get("broken_moon_sera_persuaded") or flags.get("green_hand_vex_persuaded"):
        dc -= 1
    if flags.get("broken_moon_sera_defeated") or flags.get("green_hand_vex_defeated"):
        dc += 2
    if flags.get("soft_ledger_cut_heat"):
        dc += 1
    if flags.get("mc_abandoned_prisoner"):
        dc += 1
    if flags.get("mc_took_altar_gold") and not flags.get("mc_altar_coins_washed"):
        dc += 1
    return max(8, dc)


def fallout_payoff_gp(flags: dict) -> int:
    if flags.get(FLAG_MC_HELPED_BANDIT):
        cost = PAYOFF_MERCY
    elif flags.get("soft_ledger_cut_heat") or flags.get("broken_moon_sera_defeated"):
        cost = PAYOFF_HEAT
    else:
        cost = PAYOFF_BASE
    if flags.get("mc_took_altar_gold") and not flags.get("mc_altar_coins_washed"):
        cost = max(cost, PAYOFF_HEAT)
    return cost


def fallout_should_ambush(flags: dict) -> bool:
    if flags.get(FLAG_FALLOUT_AMBUSH_DONE) or fallout_resolved(flags):
        return False
    if flags.get(FLAG_MC_HELPED_BANDIT):
        return False
    if flags.get("broken_moon_sera_defeated") or flags.get("green_hand_vex_defeated"):
        return True
    if flags.get("soft_ledger_cut_heat") and not flags.get("green_hand_named_fence"):
        return True
    return False


def note_camp_fallout_after_wharf(character: CharacterState) -> list[str]:
    flags = character.quest_flags
    if flags.get(FLAG_FALLOUT_KNOWN) or flags.get(FLAG_FALLOUT_COMPLETE):
        return []
    if not flags.get(FLAG_WHARF_COMPLETE):
        return []
    flags[FLAG_FALLOUT_KNOWN] = True
    from app.campaign_facts import record_fact_for_quest_flag

    record_fact_for_quest_flag(character, FLAG_FALLOUT_KNOWN)
    return [
        "Camp runners already whisper that the Green Hand pier went quiet — "
        "the Bandit Camp will want a word about the brass that used to move through their tents.",
        "Objective: travel to The Bandit Camp. Cut a deal, pay camp heat, or fight the captain's second.",
    ]


def _spawn_second(character: CharacterState, *, ambush: bool) -> tuple[object, list[str]]:
    monster = build_monster(character.difficulty, SECOND_TEMPLATE)
    character.in_combat = True
    character.combat_turn = "player"
    character.combat_round = 0
    character.exploration_cooldown = 1
    character.quest_flags[FLAG_FALLOUT_FIGHT_ENGAGED] = True
    from .class_features import mark_player_turn_start
    from .combat_positioning import ensure_encounter_distance

    mark_player_turn_start(character)
    open_lines = ensure_encounter_distance(character, monster_template_key(monster))
    lead = (
        "A camp second draws steel at the cookfire — steel on the pier made this tent a trap!"
        if ambush
        else "The captain's second steps out with a drawn blade. The Bandit Camp becomes a fight."
    )
    return monster, [
        lead,
        f"An enemy appears: {monster.name} ({monster.hp} HP).",
        "The creature has not attacked yet. Choose your next action.",
        *open_lines,
    ]


def try_arrive_camp_fallout_ambush(
    character: CharacterState,
) -> tuple[TurnResult, object | None] | None:
    if character.location != CAMP or character.in_combat:
        return None
    flags = character.quest_flags
    if not flags.get(FLAG_FALLOUT_KNOWN) or not fallout_should_ambush(flags):
        return None
    flags[FLAG_FALLOUT_AMBUSH_DONE] = True
    monster, events = _spawn_second(character, ambush=True)
    return TurnResult("arrive at The Bandit Camp", events, True, costs_adventure_mana=False), monster


def note_fallout_fight_fled(character: CharacterState) -> list[str]:
    if not character.quest_flags.get(FLAG_FALLOUT_FIGHT_ENGAGED):
        return []
    character.quest_flags.pop(FLAG_FALLOUT_FIGHT_ENGAGED, None)
    return [
        "You break from the tents. The camp still wants its Green Hand cut — "
        "return to deal, pay, or fight again."
    ]


def note_fallout_fight_defeated(character: CharacterState) -> list[str]:
    if not character.quest_flags.get(FLAG_FALLOUT_FIGHT_ENGAGED):
        return []
    character.quest_flags.pop(FLAG_FALLOUT_FIGHT_ENGAGED, None)
    return ["The captain's second leaves you broken. Recover, then return with coin, words, or steel."]


def note_fallout_fight_victory(
    character: CharacterState, defeated_key: str | None, level_up
) -> list[str]:
    flags = character.quest_flags
    if character.location != CAMP or not flags.get(FLAG_FALLOUT_FIGHT_ENGAGED):
        return []
    if defeated_key != SECOND_TEMPLATE:
        return []
    flags.pop(FLAG_FALLOUT_FIGHT_ENGAGED, None)
    flags[FLAG_FALLOUT_FOUGHT] = True
    character.gold = int(getattr(character, "gold", 0) or 0) + DEAL_GOLD
    events = [
        "The captain's second falls. You take a purse that once rode Green Hand brass.",
        f"You gain {DEAL_GOLD} gp from the camp purse.",
    ]
    events.extend(_complete_fallout(character, level_up, path="fought"))
    return events


def _complete_fallout(character: CharacterState, level_up, *, path: str) -> list[str]:
    flags = character.quest_flags
    if flags.get(FLAG_FALLOUT_COMPLETE):
        return []
    flags[FLAG_FALLOUT_COMPLETE] = True
    from app.campaign_facts import record_fact_for_quest_flag

    record_fact_for_quest_flag(character, FLAG_FALLOUT_COMPLETE)
    for path_flag in (FLAG_FALLOUT_DEAL, FLAG_FALLOUT_PAID, FLAG_FALLOUT_FOUGHT):
        if flags.get(path_flag):
            record_fact_for_quest_flag(character, path_flag)
    events, _, _ = grant_idempotent_story_xp(
        character,
        FALLOUT_XP,
        FLAG_STORY_XP,
        level_up,
        f"You gain {FALLOUT_XP} XP for settling the Bandit Camp Green Hand fallout ({path}).",
    )
    events.append("The Bandit Camp stops hunting Green Hand brass — for now.")
    from .river_brass_scavenge import note_river_brass_after_camp

    events.extend(note_river_brass_after_camp(character))
    return events


def try_deal_camp_fallout(engine: GameEngine, character: CharacterState, action: str):
    from .story_beat_common import one_shot_skill_check

    if character.location != CAMP or character.in_combat:
        return None
    flags = character.quest_flags
    if not flags.get(FLAG_FALLOUT_KNOWN) or fallout_resolved(flags):
        return None
    folded = _folded(action)
    if not re.search(
        r"\b(deal|negotiate|persuade|bargain|cut\s+a\s+deal|přesvědč|presvedc)\b",
        folded,
    ):
        return None
    if re.search(r"\b(pay|bribe|buy|attack|fight|zapla[tť])\b", folded):
        return None
    dc = persuade_fallout_dc(flags)
    success_extra = [
        "You cut a quiet share: the camp stops chasing Green Hand brass and slides you a runner purse.",
        f"You gain {DEAL_GOLD} gp from the deal.",
    ]
    if flags.get(FLAG_MC_HELPED_BANDIT):
        success_extra.append("Camp mercy from the wounded runner still opens doors at these tents.")
    result = one_shot_skill_check(
        engine,
        character,
        action,
        skill="Persuasion",
        dc=dc,
        challenge_id="green_hand_camp_fallout_deal",
        fail_flag=FLAG_FALLOUT_DEAL_FAILED,
        already_failed_lines=[
            "The second already refused your deal once — coin or steel remain.",
        ],
        failure_lines=[
            "The captain's second keeps a hand on their purse. Coin or steel may still settle it.",
        ],
        success_lines=success_extra,
    )
    skill = (result.save_facts or {}).get("skill") or {}
    if skill.get("success"):
        flags[FLAG_FALLOUT_DEAL] = True
        character.gold = int(getattr(character, "gold", 0) or 0) + DEAL_GOLD
        events = list(result.events)
        events.extend(_complete_fallout(character, engine._level_up, path="deal"))
        return TurnResult(
            action, events, True, save_facts=result.save_facts, costs_adventure_mana=False
        )
    return result


def try_pay_camp_fallout(character: CharacterState, action: str, level_up) -> TurnResult | None:
    from .story_beat_common import quote_or_pay_gold

    if character.location != CAMP or character.in_combat:
        return None
    flags = character.quest_flags
    if not flags.get(FLAG_FALLOUT_KNOWN) or fallout_resolved(flags):
        return None
    cost = fallout_payoff_gp(flags)
    result = quote_or_pay_gold(
        character,
        action,
        cost=cost,
        quote_line=f"Camp heat runs {cost} gp. Say you pay if you agree.",
        paid_events=[
            f"You count out {cost} gp. The captain's second pockets the heat and waves the tents quiet.",
        ],
        subjects=("camp", "heat", "second", "brass"),
    )
    if result is None:
        return None
    if not result.state_changed:
        return result
    flags[FLAG_FALLOUT_PAID] = True
    events = list(result.events)
    events.extend(_complete_fallout(character, level_up, path="paid"))
    return TurnResult(action, events, True, costs_adventure_mana=False)


def try_fight_camp_fallout(character: CharacterState, action: str):
    if character.location != CAMP or character.in_combat:
        return None
    flags = character.quest_flags
    if not flags.get(FLAG_FALLOUT_KNOWN) or fallout_resolved(flags):
        return None
    folded = _folded(action)
    if not re.search(
        r"\b(attack|fight|strike|challenge\s+(?:the\s+)?(?:second|captain)|zaútoč|zautoc|bojuj)\b",
        folded,
    ):
        return None
    monster, events = _spawn_second(character, ambush=False)
    return TurnResult(action, events, True, costs_adventure_mana=False), monster


def try_bandit_camp_fallout_arc(engine: GameEngine, character: CharacterState, action: str, monster):
    deal = try_deal_camp_fallout(engine, character, action)
    if deal is not None:
        return deal, monster
    pay = try_pay_camp_fallout(character, action, engine._level_up)
    if pay is not None:
        return pay, monster
    fight = try_fight_camp_fallout(character, action)
    if fight is not None:
        return fight
    return None


def _register_camp_combat_hook() -> None:
    from .story_beat_common import StoryCombatHook, register_story_combat_hook

    register_story_combat_hook(
        StoryCombatHook(
            engaged_flag=FLAG_FALLOUT_FIGHT_ENGAGED,
            location=CAMP,
            monster_key=SECOND_TEMPLATE,
            on_flee=note_fallout_fight_fled,
            on_player_defeat=note_fallout_fight_defeated,
            on_victory=lambda c, lu: note_fallout_fight_victory(c, SECOND_TEMPLATE, lu),
        )
    )


_register_camp_combat_hook()
