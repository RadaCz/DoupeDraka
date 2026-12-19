"""Underground River — Green Hand brass scavengers after Bandit Camp fallout.

Crates that never made the pier still wash the black water. Mercy, ferry chain,
and steel paths change DCs, gold, and ambush.
"""

from __future__ import annotations

import re
from typing import TYPE_CHECKING

from .chapter_one_progression import grant_idempotent_story_xp
from .models import CharacterState, TurnResult
from .srd_chapter_one_facts import FLAG_MC_HELPED_BANDIT

if TYPE_CHECKING:
    from .service import GameEngine

RIVER = "The Underground River"
CRYPT = "The Forgotten Crypt"
SHRINE = "The Shrine of the Forgotten"

FLAG_FALLOUT_COMPLETE = "green_hand_camp_fallout_complete"
FLAG_RIVER_KNOWN = "river_brass_scavenge_known"
FLAG_RIVER_COMPLETE = "river_brass_scavenge_complete"
FLAG_RIVER_DEAL_FAILED = "river_brass_scavenge_deal_failed"
FLAG_RIVER_DEAL = "river_brass_scavenge_deal"
FLAG_RIVER_PAID = "river_brass_scavenge_paid"
FLAG_RIVER_FOUGHT = "river_brass_scavenge_fought"
FLAG_RIVER_RECOVERED = "river_brass_scavenge_recovered"
FLAG_RIVER_FIGHT_ENGAGED = "river_brass_scavenge_fight_engaged"
FLAG_RIVER_AMBUSH_DONE = "river_brass_scavenge_ambush_done"
FLAG_STORY_XP = "story_xp_river_brass_scavenge_awarded"

SCAVENGER_TEMPLATE = "kobold"
RIVER_XP = 35
PAYOFF_BASE = 10
PAYOFF_MERCY = 5
PAYOFF_HEAT = 15
CACHE_GP = 12
CALDUS_RECOVER_GP = 8


def _folded(action: str) -> str:
    return " ".join((action or "").casefold().split())


def river_resolved(flags: dict) -> bool:
    return bool(
        flags.get(FLAG_RIVER_DEAL)
        or flags.get(FLAG_RIVER_PAID)
        or flags.get(FLAG_RIVER_FOUGHT)
        or flags.get(FLAG_RIVER_COMPLETE)
    )


def persuade_river_dc(flags: dict) -> int:
    dc = 12
    if flags.get(FLAG_MC_HELPED_BANDIT) or flags.get("green_hand_camp_fallout_deal"):
        dc -= 2
    if flags.get("mc_river_chain_secured") or flags.get("river_chain_secured"):
        dc -= 2
    if flags.get("green_hand_camp_fallout_fought") or flags.get("broken_moon_sera_defeated"):
        dc += 2
    if flags.get("soft_ledger_cut_heat"):
        dc += 1
    if flags.get("echo_ward_complete") and flags.get("waterway_silt_heart_named"):
        if flags.get("echo_ward_bound"):
            dc -= 2
        elif flags.get("echo_ward_silenced"):
            dc += 1
        elif flags.get("echo_ward_fought"):
            dc += 1
    return max(7, dc)


def river_payoff_gp(flags: dict) -> int:
    if flags.get(FLAG_MC_HELPED_BANDIT) or flags.get("green_hand_camp_fallout_deal"):
        cost = PAYOFF_MERCY
    elif flags.get("green_hand_camp_fallout_fought") or flags.get("broken_moon_sera_defeated"):
        cost = PAYOFF_HEAT
    else:
        cost = PAYOFF_BASE
    return cost


def river_should_ambush(flags: dict) -> bool:
    if flags.get(FLAG_RIVER_AMBUSH_DONE) or river_resolved(flags):
        return False
    if flags.get("green_hand_camp_fallout_fought") or flags.get("broken_moon_sera_defeated"):
        return True
    if flags.get("soft_ledger_cut_heat") and not flags.get("mc_river_chain_secured"):
        return True
    return False


def note_river_brass_after_camp(character: CharacterState) -> list[str]:
    flags = character.quest_flags
    if flags.get(FLAG_RIVER_KNOWN) or flags.get(FLAG_RIVER_COMPLETE):
        return []
    if not flags.get(FLAG_FALLOUT_COMPLETE):
        return []
    flags[FLAG_RIVER_KNOWN] = True
    from app.campaign_facts import record_fact_for_quest_flag

    record_fact_for_quest_flag(character, FLAG_RIVER_KNOWN)
    return [
        "Camp scrap still names brass that never reached the pier — "
        "it washes The Underground River where kobold scavengers pick shrine marks from the silt.",
        "Objective: from the Goblin Market, travel to the Shrine of the Forgotten, "
        "then the Sunken Corridor, then the Underground River — bargain, buy them off, "
        "recover seals for Caldus, or fight.",
    ]


def _spawn_scavenger(character: CharacterState, *, ambush: bool, engine) -> tuple[object, list[str]]:
    from .story_beat_common import begin_story_combat

    lead = (
        "Kobold scavengers spring from the black water — Green Hand steel made this silt a trap!"
        if ambush
        else "Kobold scavengers hiss and draw rusted shivs over a half-sunk brass crate."
    )
    return begin_story_combat(
        character,
        template=SCAVENGER_TEMPLATE,
        engaged_flag=FLAG_RIVER_FIGHT_ENGAGED,
        lead=lead,
        engine=engine,
    )


def try_arrive_river_ambush(
    character: CharacterState,
    engine=None,
) -> tuple[TurnResult, object | None] | None:
    if character.location != RIVER or character.in_combat:
        return None
    flags = character.quest_flags
    if not flags.get(FLAG_RIVER_KNOWN) or not river_should_ambush(flags):
        return None
    if engine is None:
        return None
    flags[FLAG_RIVER_AMBUSH_DONE] = True
    monster, events = _spawn_scavenger(character, ambush=True, engine=engine)
    return TurnResult("arrive at The Underground River", events, True, costs_adventure_mana=False), monster


def note_river_fight_fled(character: CharacterState) -> list[str]:
    if not character.quest_flags.get(FLAG_RIVER_FIGHT_ENGAGED):
        return []
    character.quest_flags.pop(FLAG_RIVER_FIGHT_ENGAGED, None)
    return [
        "You break from the black water. The silt crate still waits — return to bargain, pay, recover, or fight."
    ]


def note_river_fight_defeated(character: CharacterState) -> list[str]:
    if not character.quest_flags.get(FLAG_RIVER_FIGHT_ENGAGED):
        return []
    character.quest_flags.pop(FLAG_RIVER_FIGHT_ENGAGED, None)
    return ["The scavengers leave you broken on the bank. Recover, then return with coin, words, or steel."]


def note_river_fight_victory(
    character: CharacterState, defeated_key: str | None, level_up
) -> list[str]:
    flags = character.quest_flags
    if character.location != RIVER or not flags.get(FLAG_RIVER_FIGHT_ENGAGED):
        return []
    if defeated_key != SCAVENGER_TEMPLATE:
        return []
    flags.pop(FLAG_RIVER_FIGHT_ENGAGED, None)
    flags[FLAG_RIVER_FOUGHT] = True
    character.gold = int(getattr(character, "gold", 0) or 0) + CACHE_GP
    events = [
        "The scavengers scatter. You pry shrine-marked brass from the silt crate.",
        f"You gain {CACHE_GP} gp from the river cache.",
    ]
    events.extend(_complete_river(character, level_up, path="fought"))
    return events


def _complete_river(character: CharacterState, level_up, *, path: str) -> list[str]:
    flags = character.quest_flags
    if flags.get(FLAG_RIVER_COMPLETE):
        return []
    flags[FLAG_RIVER_COMPLETE] = True
    from app.campaign_facts import record_fact_for_quest_flag

    record_fact_for_quest_flag(character, FLAG_RIVER_COMPLETE)
    for path_flag in (FLAG_RIVER_DEAL, FLAG_RIVER_PAID, FLAG_RIVER_FOUGHT, FLAG_RIVER_RECOVERED):
        if flags.get(path_flag):
            record_fact_for_quest_flag(character, path_flag)
    events, _, _ = grant_idempotent_story_xp(
        character,
        RIVER_XP,
        FLAG_STORY_XP,
        level_up,
        f"You gain {RIVER_XP} XP for settling the river brass scavengers ({path}).",
    )
    events.append("The Underground River silt goes quiet — no more Green Hand brass in the current.")
    from .green_hand_coda import note_coda_ready_after_river

    events.extend(note_coda_ready_after_river(character))
    return events


def try_deal_river(engine: GameEngine, character: CharacterState, action: str):
    from .story_beat_common import one_shot_skill_check

    if character.location != RIVER or character.in_combat:
        return None
    flags = character.quest_flags
    if not flags.get(FLAG_RIVER_KNOWN) or river_resolved(flags):
        return None
    folded = _folded(action)
    if not re.search(
        r"\b(deal|negotiate|persuade|bargain|přesvědč|presvedc)\b",
        folded,
    ):
        return None
    if re.search(r"\b(pay|bribe|buy|attack|fight|recover|investigate|zapla[tť])\b", folded):
        return None
    dc = persuade_river_dc(flags)
    share = CACHE_GP // 2
    result = one_shot_skill_check(
        engine,
        character,
        action,
        skill="Persuasion",
        dc=dc,
        challenge_id="river_brass_scavenge_deal",
        fail_flag=FLAG_RIVER_DEAL_FAILED,
        already_failed_lines=[
            "The scavengers already refused your bargain once — coin, recovery, or steel remain.",
        ],
        failure_lines=[
            "The scavengers clutch the silt crate. Coin, recovery for Caldus, or steel may still move them.",
        ],
        success_lines=[
            "You bargain the scavengers off the crate — they keep scrap; shrine marks stay with you.",
            f"You gain {share} gp from the shared silt purse.",
        ],
    )
    skill = (result.save_facts or {}).get("skill") or {}
    if skill.get("success"):
        flags[FLAG_RIVER_DEAL] = True
        character.gold = int(getattr(character, "gold", 0) or 0) + share
        events = list(result.events)
        events.extend(_complete_river(character, engine._level_up, path="deal"))
        return TurnResult(
            action, events, True, save_facts=result.save_facts, costs_adventure_mana=False
        )
    return result


def try_pay_river(character: CharacterState, action: str, level_up) -> TurnResult | None:
    from .story_beat_common import quote_or_pay_gold

    if character.location != RIVER or character.in_combat:
        return None
    flags = character.quest_flags
    if not flags.get(FLAG_RIVER_KNOWN) or river_resolved(flags):
        return None
    cost = river_payoff_gp(flags)
    result = quote_or_pay_gold(
        character,
        action,
        cost=cost,
        quote_line=f"The scavengers want {cost} gp to leave the silt. Say you pay if you agree.",
        paid_events=[
            f"You count out {cost} gp. The scavengers melt into the tunnels and leave the silt crate.",
        ],
        subjects=("scavenger", "river", "silt", "brass"),
    )
    if result is None:
        return None
    if not result.state_changed:
        return result
    flags[FLAG_RIVER_PAID] = True
    events = list(result.events)
    events.extend(_complete_river(character, level_up, path="paid"))
    return TurnResult(action, events, True, costs_adventure_mana=False)


def try_recover_river_seals(engine: GameEngine, character: CharacterState, action: str):
    if character.location != RIVER or character.in_combat:
        return None
    flags = character.quest_flags
    if not flags.get(FLAG_RIVER_KNOWN) or river_resolved(flags):
        return None
    if flags.get(FLAG_RIVER_RECOVERED):
        return None
    folded = _folded(action)
    if not re.search(
        r"\b(recover|retrieve|investigate|search|study|examine|prohledej|prozkoumej)\b",
        folded,
    ):
        return None
    dc = 11
    if flags.get("mc_river_chain_secured") or flags.get("river_chain_secured"):
        dc -= 2
    if flags.get("broken_moon_sera_exposed") or flags.get("green_hand_vex_exposed"):
        dc -= 1
    if flags.get("echo_ward_complete") and flags.get("waterway_silt_heart_named"):
        if flags.get("echo_ward_bound"):
            dc -= 2
        elif flags.get("echo_ward_silenced"):
            dc += 1
    check, success, lucky = engine.skill_check(character, "Investigation", dc)
    skill_facts = {
        "skill": "Investigation",
        "dc": dc,
        "total": check.total,
        "success": success,
        "challenge_id": "river_brass_scavenge_recover",
    }
    if not success:
        return TurnResult(
            action,
            [
                f"Investigation check: {check.total} vs DC {dc} — failure.{lucky}",
                "Silt clouds the marks — try words, coin, or steel.",
            ],
            True,
            save_facts={"skill": skill_facts},
            costs_adventure_mana=False,
        )
    flags[FLAG_RIVER_RECOVERED] = True
    events = [
        f"Investigation check: {check.total} vs DC {dc} — success.{lucky}",
        "You lift shrine-marked seals from the silt crate — enough for Caldus to close the river ledger.",
        "Take the seals to Caldus at the Shrine of the Forgotten.",
    ]
    return TurnResult(
        action, events, True, save_facts={"skill": skill_facts}, costs_adventure_mana=False
    )


def try_report_river_to_caldus(character: CharacterState, action: str, level_up):
    if character.location != SHRINE or character.in_combat:
        return None
    flags = character.quest_flags
    if not flags.get(FLAG_RIVER_RECOVERED) or flags.get(FLAG_RIVER_COMPLETE):
        return None
    folded = _folded(action)
    if not (
        "caldus" in folded
        and re.search(r"\b(river|silt|seal|brass|scavenge|kobold|proof|report)\b", folded)
    ):
        return None
    character.gold = int(getattr(character, "gold", 0) or 0) + CALDUS_RECOVER_GP
    events = [
        "Caldus reads the silt-stained seals. The shrine coffer answers.",
        f"He pays {CALDUS_RECOVER_GP} gp for closing the river brass ledger.",
    ]
    events.extend(_complete_river(character, level_up, path="recovered"))
    return TurnResult(action, events, True, costs_adventure_mana=False)


def try_fight_river(character: CharacterState, action: str, engine):
    if character.location != RIVER or character.in_combat:
        return None
    flags = character.quest_flags
    if not flags.get(FLAG_RIVER_KNOWN) or river_resolved(flags):
        return None
    folded = _folded(action)
    if not re.search(
        r"\b(attack|fight|strike|scavenge|kobold|zaútoč|zautoc|bojuj)\b",
        folded,
    ):
        return None
    if re.search(r"\b(pay|bribe|persuade|negotiate|recover|investigate)\b", folded):
        return None
    monster, events = _spawn_scavenger(character, ambush=False, engine=engine)
    return TurnResult(action, events, True, costs_adventure_mana=False), monster


def try_river_brass_scavenge_arc(
    engine: GameEngine, character: CharacterState, action: str, monster
):
    report = try_report_river_to_caldus(character, action, engine._level_up)
    if report is not None:
        return report, monster
    recover = try_recover_river_seals(engine, character, action)
    if recover is not None:
        return recover, monster
    deal = try_deal_river(engine, character, action)
    if deal is not None:
        return deal, monster
    pay = try_pay_river(character, action, engine._level_up)
    if pay is not None:
        return pay, monster
    fight = try_fight_river(character, action, engine)
    if fight is not None:
        return fight
    return None


def _register_river_combat_hook() -> None:
    from .story_beat_common import StoryCombatHook, register_story_combat_hook

    register_story_combat_hook(
        StoryCombatHook(
            engaged_flag=FLAG_RIVER_FIGHT_ENGAGED,
            location=RIVER,
            monster_key=SCAVENGER_TEMPLATE,
            on_flee=note_river_fight_fled,
            on_player_defeat=note_river_fight_defeated,
            on_victory=lambda c, lu: note_river_fight_victory(c, SCAVENGER_TEMPLATE, lu),
        )
    )


_register_river_combat_hook()
