"""Broken Moon Wharf — Green Hand continuation after the North Brass Yard.

Last shrine-brass crate under a broken-moon mark. How Vex fell, Ch1 mercy,
altar heat, and Mara's ferry change DCs, gold, ambush, and rewards.
"""

from __future__ import annotations

import re
from typing import TYPE_CHECKING

from .chapter_one_progression import grant_idempotent_story_xp
from .models import CharacterState, TurnResult
from .srd_chapter_one_facts import FLAG_MC_HELPED_BANDIT

if TYPE_CHECKING:
    from .service import GameEngine

WHARF = "The Broken Moon Wharf"
LANDING = "The Moonbroken Landing"
MARKET = "The Goblin Market"
SOFT_LEDGER = "The Soft Ledger Cut"
SHRINE = "The Shrine of the Forgotten"
RIVER = "The Underground River"

FLAG_ADVENTURE_COMPLETE = "green_hand_adventure_complete"
FLAG_WHARF_KNOWN = "broken_moon_wharf_known"
FLAG_WHARF_ARRIVED = "broken_moon_wharf_arrived"
FLAG_WHARF_AMBUSH_DONE = "broken_moon_wharf_ambush_done"
FLAG_WHARF_FIGHT_ENGAGED = "broken_moon_wharf_fight_engaged"
FLAG_SERA_PERSUADED = "broken_moon_sera_persuaded"
FLAG_SERA_BOUGHT = "broken_moon_sera_bought"
FLAG_SERA_EXPOSED = "broken_moon_sera_exposed"
FLAG_SERA_DEFEATED = "broken_moon_sera_defeated"
FLAG_WHARF_COMPLETE = "broken_moon_wharf_complete"
FLAG_SERA_PERSUADE_FAILED = "broken_moon_sera_persuade_failed"
FLAG_STORY_XP = "story_xp_broken_moon_wharf_awarded"

SERA_TEMPLATE = "bandit"
WHARF_XP = 50
CRATE_HUSH_BASE = 16
CRATE_HUSH_CUSTOMER = 10
CRATE_HUSH_ALTAR = 22
CRATE_CACHE_GP = 14
CALDUS_CRATE_GP = 12

PERSUADE_DC_BASE = 14
INVESTIGATE_DC_BASE = 12


def _folded(action: str) -> str:
    return " ".join((action or "").casefold().split())


def sera_resolved(flags: dict) -> bool:
    return bool(
        flags.get(FLAG_SERA_PERSUADED)
        or flags.get(FLAG_SERA_BOUGHT)
        or flags.get(FLAG_SERA_DEFEATED)
        or flags.get(FLAG_WHARF_COMPLETE)
    )


def persuade_sera_dc(flags: dict) -> int:
    dc = PERSUADE_DC_BASE
    if flags.get("green_hand_vex_persuaded") or flags.get("green_hand_named_fence"):
        dc -= 2
    if flags.get("green_hand_vex_bought_off") or flags.get("green_hand_customer_rate"):
        dc -= 1
    if flags.get("green_hand_vex_defeated") or flags.get("soft_ledger_cut_heat"):
        dc += 2
    if flags.get(FLAG_MC_HELPED_BANDIT) or flags.get("green_hand_safe_passage"):
        dc -= 1
    if flags.get("mc_abandoned_prisoner"):
        dc += 1
    if flags.get("mc_river_chain_secured") or flags.get("river_chain_secured"):
        dc -= 1
    return max(8, dc)


def investigate_crate_dc(flags: dict) -> int:
    dc = INVESTIGATE_DC_BASE
    if flags.get("green_hand_vex_exposed"):
        dc -= 2
    if flags.get("mc_freed_prisoner"):
        dc -= 1
    if flags.get("green_hand_partial_intel"):
        dc += 1
    return max(8, dc)


def crate_hush_gp(flags: dict) -> int:
    if flags.get("green_hand_customer_rate") or flags.get("green_hand_vex_bought_off"):
        cost = CRATE_HUSH_CUSTOMER
    else:
        cost = CRATE_HUSH_BASE
    if flags.get("mc_took_altar_gold") and not flags.get("mc_altar_coins_washed"):
        cost = max(cost, CRATE_HUSH_ALTAR)
    if flags.get("green_hand_safe_passage") or flags.get(FLAG_MC_HELPED_BANDIT):
        cost = max(6, cost - 3)
    return cost


def wharf_should_ambush(flags: dict) -> bool:
    if flags.get(FLAG_WHARF_AMBUSH_DONE):
        return False
    if flags.get("green_hand_vex_defeated") or flags.get("soft_ledger_cut_heat"):
        return True
    if flags.get("green_hand_toll_fought") and not flags.get("green_hand_named_fence"):
        return True
    return False


def note_wharf_known_after_vex(character: CharacterState) -> list[str]:
    """Call when Green Hand adventure completes — opens the wharf quest."""
    flags = character.quest_flags
    if flags.get(FLAG_WHARF_KNOWN) or flags.get(FLAG_WHARF_COMPLETE):
        return []
    flags[FLAG_WHARF_KNOWN] = True
    from app.campaign_facts import record_fact_for_quest_flag

    record_fact_for_quest_flag(character, FLAG_WHARF_KNOWN)
    return [
        "A Soft Ledger scrap still names one pier warehouse: The Broken Moon Wharf — "
        "the last shrine-brass crate under a broken-moon mark.",
        "Objective: travel to The Broken Moon Wharf. Negotiate with Sera, buy the crate hush, "
        "investigate seals for Caldus, or fight — your Vex path changes the pier.",
    ]


def _spawn_sera(character: CharacterState, *, ambush: bool, engine) -> tuple[object, list[str]]:
    from .story_beat_common import begin_story_combat

    lead = (
        "Dock toughs spring from behind stacked crates — Green Hand heat made this pier a trap!"
        if ambush
        else "Sera draws a short blade. The Broken Moon Wharf becomes a fight."
    )
    return begin_story_combat(
        character,
        template=SERA_TEMPLATE,
        engaged_flag=FLAG_WHARF_FIGHT_ENGAGED,
        lead=lead,
        engine=engine,
    )


def try_arrive_wharf_ambush(
    character: CharacterState,
    engine=None,
) -> tuple[TurnResult, object | None] | None:
    if character.location != WHARF or character.in_combat:
        return None
    flags = character.quest_flags
    if not flags.get(FLAG_WHARF_KNOWN):
        return None
    if not wharf_should_ambush(flags):
        if not flags.get(FLAG_WHARF_ARRIVED):
            flags[FLAG_WHARF_ARRIVED] = True
        return None
    if engine is None:
        return None
    flags[FLAG_WHARF_ARRIVED] = True
    flags[FLAG_WHARF_AMBUSH_DONE] = True
    monster, events = _spawn_sera(character, ambush=True, engine=engine)
    return TurnResult("arrive at The Broken Moon Wharf", events, True, costs_adventure_mana=False), monster


def note_wharf_fight_fled(character: CharacterState) -> list[str]:
    if not character.quest_flags.get(FLAG_WHARF_FIGHT_ENGAGED):
        return []
    character.quest_flags.pop(FLAG_WHARF_FIGHT_ENGAGED, None)
    return [
        "You break from the wharf. The last brass crate still waits — "
        "return to negotiate, buy hush, investigate, or fight again."
    ]


def note_wharf_fight_defeated(character: CharacterState) -> list[str]:
    if not character.quest_flags.get(FLAG_WHARF_FIGHT_ENGAGED):
        return []
    character.quest_flags.pop(FLAG_WHARF_FIGHT_ENGAGED, None)
    return [
        "Sera's toughs leave you broken. Recover, then return with coin, words, or steel."
    ]


def note_wharf_fight_victory(
    character: CharacterState, defeated_key: str | None, level_up
) -> list[str]:
    flags = character.quest_flags
    if character.location != WHARF or not flags.get(FLAG_WHARF_FIGHT_ENGAGED):
        return []
    if defeated_key != SERA_TEMPLATE:
        return []
    flags.pop(FLAG_WHARF_FIGHT_ENGAGED, None)
    flags[FLAG_SERA_DEFEATED] = True
    character.gold = int(getattr(character, "gold", 0) or 0) + CRATE_CACHE_GP
    events = [
        "Sera falls among broken-moon crates. You pry the last shrine-brass purse free.",
        f"You gain {CRATE_CACHE_GP} gp from the pier cache.",
    ]
    events.extend(_complete_wharf(character, level_up, path="fought"))
    return events


def _complete_wharf(character: CharacterState, level_up, *, path: str) -> list[str]:
    flags = character.quest_flags
    if flags.get(FLAG_WHARF_COMPLETE):
        return []
    flags[FLAG_WHARF_COMPLETE] = True
    from app.campaign_facts import record_fact_for_quest_flag

    record_fact_for_quest_flag(character, FLAG_WHARF_COMPLETE)
    for path_flag in (
        FLAG_SERA_PERSUADED,
        FLAG_SERA_BOUGHT,
        FLAG_SERA_DEFEATED,
        FLAG_SERA_EXPOSED,
    ):
        if flags.get(path_flag):
            record_fact_for_quest_flag(character, path_flag)
    events, _, _ = grant_idempotent_story_xp(
        character,
        WHARF_XP,
        FLAG_STORY_XP,
        level_up,
        f"You gain {WHARF_XP} XP for closing the Broken Moon Wharf crate ({path}).",
    )
    events.append(
        "The last Green Hand shrine-brass crate is settled — the broken-moon pier goes quiet."
    )
    from .bandit_camp_fallout import note_camp_fallout_after_wharf

    events.extend(note_camp_fallout_after_wharf(character))
    return events


def try_persuade_sera(engine: GameEngine, character: CharacterState, action: str):
    from .story_beat_common import one_shot_skill_check

    if character.location != WHARF or character.in_combat:
        return None
    flags = character.quest_flags
    if not flags.get(FLAG_WHARF_KNOWN) or sera_resolved(flags):
        return None
    folded = _folded(action)
    if not re.search(
        r"\b(persuade|negotiate|convince|reason|přesvědč|presvedc)\b",
        folded,
    ):
        return None
    if re.search(r"\b(pay|bribe|buy|attack|fight|zapla[tť]|zaútoč|zautoc)\b", folded):
        return None

    from .story_beat_common import is_persuasion_inquiry

    if is_persuasion_inquiry(folded, subjects=("sera", "crate", "wharf", "pier")):
        dc = persuade_sera_dc(flags)
        cost = crate_hush_gp(flags)
        return TurnResult(
            action,
            [
                f"Sera guards the last broken-moon crate — a real Persuasion attempt is DC {dc}. "
                f"Name persuading her when you mean it, pay {cost} gp crate hush, investigate seals, or draw steel."
            ],
            False,
            costs_adventure_mana=False,
        )

    dc = persuade_sera_dc(flags)
    success_extra = [
        "Sera exhales and slides the broken-moon crate aside — no more shrine brass leaves this pier.",
    ]
    if flags.get("green_hand_vex_persuaded"):
        success_extra.append("Word that Vex stepped back opens her ledger faster.")
    if flags.get(FLAG_MC_HELPED_BANDIT):
        success_extra.append("A debt-runner signal from camp mercy softens her stance.")
    result = one_shot_skill_check(
        engine,
        character,
        action,
        skill="Persuasion",
        dc=dc,
        challenge_id="broken_moon_sera_persuade",
        fail_flag=FLAG_SERA_PERSUADE_FAILED,
        already_failed_lines=[
            "Sera already refused your words once — coin, seals, or steel remain.",
        ],
        failure_lines=[
            "Sera keeps a hand on the crate lid. Coin, seals, or steel may still move her.",
        ],
        success_lines=success_extra,
    )
    skill = (result.save_facts or {}).get("skill") or {}
    if skill.get("success"):
        flags[FLAG_SERA_PERSUADED] = True
        events = list(result.events)
        events.extend(_complete_wharf(character, engine._level_up, path="persuaded"))
        return TurnResult(
            action,
            events,
            True,
            save_facts=result.save_facts,
            costs_adventure_mana=False,
        )
    return result


def try_buy_crate_hush(character: CharacterState, action: str, level_up) -> TurnResult | None:
    from .story_beat_common import quote_or_pay_gold

    if character.location != WHARF or character.in_combat:
        return None
    flags = character.quest_flags
    if not flags.get(FLAG_WHARF_KNOWN) or sera_resolved(flags):
        return None
    cost = crate_hush_gp(flags)
    paid = [
        f"You count out {cost} gp. Sera pockets the hush and unlocks the broken-moon crate for quiet scrap.",
    ]
    if flags.get("green_hand_customer_rate"):
        paid.append("Customer rates from the Soft Ledger kept the pier price honest.")
    result = quote_or_pay_gold(
        character,
        action,
        cost=cost,
        quote_line=f"Sera names crate hush: {cost} gp. Say you pay if you agree.",
        paid_events=paid,
        subjects=("sera", "crate", "hush", "wharf"),
    )
    if result is None:
        return None
    if not result.state_changed:
        return result
    flags[FLAG_SERA_BOUGHT] = True
    events = list(result.events)
    events.extend(_complete_wharf(character, level_up, path="bought"))
    return TurnResult(action, events, True, costs_adventure_mana=False)


def try_investigate_wharf(engine: GameEngine, character: CharacterState, action: str):
    if character.location != WHARF or character.in_combat:
        return None
    flags = character.quest_flags
    if not flags.get(FLAG_WHARF_KNOWN) or sera_resolved(flags):
        return None
    if flags.get(FLAG_SERA_EXPOSED):
        return None
    folded = _folded(action)
    if not re.search(
        r"\b(investigate|inspect|search|study|examine|prohledej|prozkoumej)\b",
        folded,
    ) and not re.search(r"\b(crate\s+seals?|broken[- ]moon\s+seals?|wax\s+seals?)\b", folded):
        return None

    from .story_beat_common import is_investigation_inquiry

    if is_investigation_inquiry(
        folded,
        subjects=("wharf", "crate", "seal", "seals", "sera", "broken", "moon", "pier", "wax"),
    ):
        dc = investigate_crate_dc(flags)
        return TurnResult(
            action,
            [
                f"The broken-moon crate seals hide behind Sera's ledger — a real Investigation attempt is DC {dc}. "
                "Name investigating the seals when you mean it, pay crate hush, persuade her, or draw steel."
            ],
            False,
            costs_adventure_mana=False,
        )

    dc = investigate_crate_dc(flags)
    check, success, lucky = engine.skill_check(character, "Investigation", dc)
    skill_facts = {
        "skill": "Investigation",
        "dc": dc,
        "total": check.total,
        "success": success,
        "challenge_id": "broken_moon_crate_investigate",
    }
    if not success:
        return TurnResult(
            action,
            [
                f"Investigation check: {check.total} vs DC {dc} — failure.{lucky}",
                "Wax seals smear — try words, coin, or steel.",
            ],
            True,
            save_facts={"skill": skill_facts},
            costs_adventure_mana=False,
        )
    flags[FLAG_SERA_EXPOSED] = True
    events = [
        f"Investigation check: {check.total} vs DC {dc} — success.{lucky}",
        "You copy the broken-moon crate seals — enough for Caldus to close the pier ledger.",
        "Take the seals to Caldus at the Shrine of the Forgotten.",
    ]
    if flags.get("green_hand_vex_exposed"):
        events.insert(1, "Vex's manifests taught you the seal pattern — the crate opens cleaner.")
    return TurnResult(
        action, events, True, save_facts={"skill": skill_facts}, costs_adventure_mana=False
    )


def try_report_wharf_to_caldus(character: CharacterState, action: str, level_up):
    if character.location != SHRINE or character.in_combat:
        return None
    flags = character.quest_flags
    if not flags.get(FLAG_SERA_EXPOSED) or flags.get(FLAG_WHARF_COMPLETE):
        return None
    folded = _folded(action)
    if not (
        "caldus" in folded
        and re.search(r"\b(crate|seal|wharf|broken\s*moon|brass|sera|proof|report)\b", folded)
    ):
        return None
    character.gold = int(getattr(character, "gold", 0) or 0) + CALDUS_CRATE_GP
    events = [
        "Caldus reads the broken-moon seals. The shrine coffer answers.",
        f"He pays {CALDUS_CRATE_GP} gp for closing the last Green Hand pier crate.",
    ]
    events.extend(_complete_wharf(character, level_up, path="exposed"))
    return TurnResult(action, events, True, costs_adventure_mana=False)


def try_fight_sera(character: CharacterState, action: str, engine):
    if character.location != WHARF or character.in_combat:
        return None
    flags = character.quest_flags
    if not flags.get(FLAG_WHARF_KNOWN) or sera_resolved(flags):
        return None
    folded = _folded(action)
    if not re.search(
        r"\b(attack|fight|strike|assault|challenge\s+sera|zaútoč|zautoc|bojuj)\b",
        folded,
    ):
        return None
    monster, events = _spawn_sera(character, ambush=False, engine=engine)
    return TurnResult(action, events, True, costs_adventure_mana=False), monster


def try_broken_moon_wharf_arc(engine: GameEngine, character: CharacterState, action: str, monster):
    report = try_report_wharf_to_caldus(character, action, engine._level_up)
    if report is not None:
        return report, monster

    investigate = try_investigate_wharf(engine, character, action)
    if investigate is not None:
        return investigate, monster

    persuade = try_persuade_sera(engine, character, action)
    if persuade is not None:
        return persuade, monster

    buy = try_buy_crate_hush(character, action, engine._level_up)
    if buy is not None:
        return buy, monster

    fight = try_fight_sera(character, action, engine)
    if fight is not None:
        return fight

    return None


def _register_wharf_combat_hook() -> None:
    from .story_beat_common import StoryCombatHook, register_story_combat_hook

    register_story_combat_hook(
        StoryCombatHook(
            engaged_flag=FLAG_WHARF_FIGHT_ENGAGED,
            location=WHARF,
            monster_key=SERA_TEMPLATE,
            on_flee=note_wharf_fight_fled,
            on_player_defeat=note_wharf_fight_defeated,
            on_victory=lambda c, lu: note_wharf_fight_victory(c, SERA_TEMPLATE, lu),
        )
    )


_register_wharf_combat_hook()
