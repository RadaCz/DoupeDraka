"""Post–Echo Ward — the named silt-heart stirs again at the Underground River.

Playable continuation for heroes who closed the Green Hand river crate before the
Echo Ward. Echo outcome (bind / silence / steel) changes DCs and approaches — not
another smuggler bargain.
"""

from __future__ import annotations

import re
from typing import TYPE_CHECKING

from .chapter_one_progression import grant_idempotent_story_xp
from .models import CharacterState, TurnResult
from .river_brass_scavenge import FLAG_RIVER_COMPLETE, FLAG_RIVER_KNOWN, RIVER
from .story_beat_common import begin_story_combat, fold_action
from .waterway_arc import FLAG_SILT_HEART_NAMED

if TYPE_CHECKING:
    from .service import GameEngine

FLAG_SETTLED = "silt_heart_echo_settled"
FLAG_QUIET = "silt_heart_echo_quiet"
FLAG_MEMORY = "silt_heart_echo_memory"
FLAG_STEEL = "silt_heart_echo_steel"
FLAG_FIGHT_ENGAGED = "silt_heart_echo_fight_engaged"
FLAG_STORY_XP = "story_xp_silt_heart_echo_awarded"
FLAG_ATTUNED = "silt_heart_echo_attuned"
FLAG_AGITATED = "silt_heart_echo_agitated"
FLAG_SOFT_LEDGER_HUSH = "soft_ledger_silt_crossing_hush"

ECHO_XP = 40
WASHED_BRASS_GP = 10
ECHO_TOUCHED_TEMPLATE = "kobold"


def _folded(action: str) -> str:
    return fold_action(action)


def reconcile_silt_heart_ledger_hush(character: CharacterState) -> bool:
    """Backfill hush for saves that settled quiet before FLAG_SOFT_LEDGER_HUSH shipped."""
    flags = character.quest_flags
    if (
        flags.get(FLAG_SETTLED)
        and flags.get(FLAG_QUIET)
        and flags.get("soft_ledger_cut_read")
        and not flags.get(FLAG_SOFT_LEDGER_HUSH)
    ):
        flags[FLAG_SOFT_LEDGER_HUSH] = True
        return True
    return False


def silt_heart_echo_eligible(flags: dict) -> bool:
    return bool(
        flags.get("echo_ward_complete")
        and flags.get(FLAG_SILT_HEART_NAMED)
        and flags.get(FLAG_RIVER_KNOWN)
        and flags.get(FLAG_RIVER_COMPLETE)
        and not flags.get(FLAG_SETTLED)
    )


def _has_echo_charm(character: CharacterState) -> bool:
    inv = {str(i).casefold() for i in (character.inventory or [])}
    return "echo warning charm" in inv


def _listenish(folded: str) -> bool:
    return bool(
        re.search(
            r"\b(listen|hear|pulse|silt|heart|commune|study|focus|naslouchej|poslouchej|srdce|siltu)\b",
            folded,
        )
    )


def _fightish(folded: str) -> bool:
    return bool(
        re.search(r"\b(attack|fight|strike|cut|steel|zaútoč|zautoc|bojuj)\b", folded)
    )


def _dc_bump(flags: dict) -> int:
    return 1 if flags.get(FLAG_AGITATED) else 0


def _attune_skill_and_dc(flags: dict) -> tuple[str, int]:
    if flags.get("echo_ward_bound"):
        return "Religion", 10
    return "Perception", 11


def _try_attunement(
    engine: "GameEngine", character: CharacterState, action: str, monster
):
    """First listen beat — name the conflict before memory, hush, or steel settles it."""
    flags = character.quest_flags
    if flags.get(FLAG_ATTUNED):
        return None
    skill, dc = _attune_skill_and_dc(flags)
    check, success, lucky = engine.skill_check(character, skill, dc)
    flags[FLAG_ATTUNED] = True
    if not success:
        flags[FLAG_AGITATED] = True
    skill_facts = {
        "skill": skill,
        "dc": dc,
        "total": check.total,
        "success": success,
        "challenge_id": "silt_heart_echo_attune",
    }
    ledger_tail = (
        " Nib's Soft Ledger cut listens too — the ferry stones are not done counting your Echo rite."
        if flags.get("soft_ledger_cut_read")
        else " Caldus still wants river proof sealed before pilgrims lose the bell's hum."
    )
    if success:
        events = [
            f"{skill} check: {check.total} vs DC {dc} — success.{lucky}",
            "You catch the silt-heart's rhythm — not scavenger coin this time, but the haunt "
            "your crypt rite left jealous in the mud.",
            "An echo-touched remnant turns below; answer it with bound memory, muted steps, or steel."
            + ledger_tail,
        ]
    else:
        events = [
            f"{skill} check: {check.total} vs DC {dc} — failure.{lucky}",
            "The pulse slips once, then doubles — foam gathers at the chain anchor and something brass-eyed "
            "tests whether you still hear your own warning.",
            "Listen again while the rhythm is named, or strike before the remnant climbs."
            + ledger_tail,
        ]
    return (
        TurnResult(
            action,
            events,
            True,
            save_facts={"skill": skill_facts},
            costs_adventure_mana=False,
        ),
        monster,
    )


def _settle(
    character: CharacterState,
    level_up,
    *,
    path: str,
    path_flag: str,
    events: list[str],
) -> list[str]:
    flags = character.quest_flags
    flags[FLAG_SETTLED] = True
    flags[path_flag] = True
    flags.pop(FLAG_AGITATED, None)
    from app.campaign_facts import record_fact_for_quest_flag

    record_fact_for_quest_flag(character, FLAG_SETTLED)
    record_fact_for_quest_flag(character, path_flag)
    if path_flag == FLAG_QUIET and flags.get("soft_ledger_cut_read"):
        flags[FLAG_SOFT_LEDGER_HUSH] = True
        events.append(
            "The crossing hush crosses Nib's cut on the ledger — market heat eases a finger-width."
        )
    character.gold = int(getattr(character, "gold", 0) or 0) + WASHED_BRASS_GP
    events.append(
        f"Washed shrine brass yields {WASHED_BRASS_GP} gp from the settling silt."
    )
    xp_events, _, _ = grant_idempotent_story_xp(
        character,
        ECHO_XP,
        FLAG_STORY_XP,
        level_up,
        f"You gain {ECHO_XP} XP for answering the silt-heart echo ({path}).",
    )
    events.extend(xp_events)
    return events


def try_silt_heart_echo(
    engine: "GameEngine", character: CharacterState, action: str, monster
):
    if character.location != RIVER or character.in_combat:
        return None
    flags = character.quest_flags
    if not silt_heart_echo_eligible(flags):
        return None
    folded = _folded(action)
    if not _listenish(folded) and not _fightish(folded):
        return None
    if _fightish(folded) and re.search(r"\b(pay|bribe|negotiate|recover)\b", folded):
        return None

    if _listenish(folded) and not _fightish(folded):
        attune = _try_attunement(engine, character, action, monster)
        if attune is not None:
            return attune

    if _fightish(folded):
        flags[FLAG_ATTUNED] = True
        lead = (
            "Brass foam boils up — an echo-touched scavenger remnant claws out of the silt-heart, "
            "angry that steel already ended the crypt warning."
            if flags.get("echo_ward_fought")
            else (
                "You strike the churning silt — something small and brass-eyed surges up to meet the blade."
            )
        )
        m, events = begin_story_combat(
            character,
            template=ECHO_TOUCHED_TEMPLATE,
            engaged_flag=FLAG_FIGHT_ENGAGED,
            lead=lead,
            engine=engine,
        )
        return TurnResult(action, events, True, costs_adventure_mana=False), m

    if flags.get("echo_ward_bound"):
        dc = 12 + _dc_bump(flags)
        if _has_echo_charm(character):
            dc = max(8, dc - 2)
        skill = "Religion"
        check, success, lucky = engine.skill_check(character, skill, dc)
        skill_facts = {
            "skill": skill,
            "dc": dc,
            "total": check.total,
            "success": success,
            "challenge_id": "silt_heart_echo_memory",
        }
        if success:
            events = [
                f"{skill} check: {check.total} vs DC {dc} — success.{lucky}",
                "The silt-heart answers your bound warning — memory rides the black water like a pilgrim bell.",
                "It settles without kobold claws; Caldus will feel the hum you kept.",
            ]
            events = _settle(
                character,
                engine._level_up,
                path="memory",
                path_flag=FLAG_MEMORY,
                events=events,
            )
            return (
                TurnResult(
                    action,
                    events,
                    True,
                    save_facts={"skill": skill_facts},
                    costs_adventure_mana=False,
                ),
                monster,
            )
        flags[FLAG_AGITATED] = True
        events = [
            f"{skill} check: {check.total} vs DC {dc} — failure.{lucky}",
            "The pulse slips your grasp — steel or a hushed step may still calm it.",
        ]
        return (
            TurnResult(
                action, events, True, save_facts={"skill": skill_facts}, costs_adventure_mana=False
            ),
            monster,
        )

    if flags.get("echo_ward_silenced"):
        dc = 13 + _dc_bump(flags)
        if flags.get("muted_brass_stealth_ready"):
            dc = max(8, dc - 2)
            flags.pop("muted_brass_stealth_ready", None)
            flags["muted_brass_dust_spent"] = True
        elif flags.get("muted_brass_dust_spent"):
            dc = max(9, dc - 1)
        check, success, lucky = engine.skill_check(character, "Stealth", dc)
        skill_facts = {
            "skill": "Stealth",
            "dc": dc,
            "total": check.total,
            "success": success,
            "challenge_id": "silt_heart_echo_quiet",
        }
        if success:
            events = [
                f"Stealth check: {check.total} vs DC {dc} — success.{lucky}",
                "You slip through the silt-heart's rhythm without waking another haunt — "
                "the silence you bought in the crypt buys this crossing too.",
            ]
            events = _settle(
                character,
                engine._level_up,
                path="quiet",
                path_flag=FLAG_QUIET,
                events=events,
            )
            return (
                TurnResult(
                    action,
                    events,
                    True,
                    save_facts={"skill": skill_facts},
                    costs_adventure_mana=False,
                ),
                monster,
            )
        flags[FLAG_AGITATED] = True
        events = [
            f"Stealth check: {check.total} vs DC {dc} — failure.{lucky}",
            "The pulse ripples anyway — try memory with the charm you bound, or meet what rises with steel.",
        ]
        return (
            TurnResult(
                action, events, True, save_facts={"skill": skill_facts}, costs_adventure_mana=False
            ),
            monster,
        )

    # Generic listen after echo — Investigation fail-forward still settles on repeat
    dc = 12 + _dc_bump(flags)
    check, success, lucky = engine.skill_check(character, "Investigation", dc)
    skill_facts = {
        "skill": "Investigation",
        "dc": dc,
        "total": check.total,
        "success": success,
        "challenge_id": "silt_heart_echo_study",
    }
    if success:
        events = [
            f"Investigation check: {check.total} vs DC {dc} — success.{lucky}",
            "You map how the silt-heart borrows your crypt outcome — the current eases when you name what changed.",
        ]
        path_flag = FLAG_MEMORY if flags.get("echo_ward_bound") else FLAG_QUIET
        events = _settle(
            character,
            engine._level_up,
            path="study",
            path_flag=path_flag,
            events=events,
        )
        return (
            TurnResult(
                action, events, True, save_facts={"skill": skill_facts}, costs_adventure_mana=False
            ),
            monster,
        )
    flags[FLAG_AGITATED] = True
    events = [
        f"Investigation check: {check.total} vs DC {dc} — failure.{lucky}",
        "The pulse keeps turning — steel may be the only language it answers now.",
    ]
    return (
        TurnResult(
            action, events, True, save_facts={"skill": skill_facts}, costs_adventure_mana=False
        ),
        monster,
    )


def note_silt_heart_echo_fled(character: CharacterState) -> list[str]:
    if not character.quest_flags.get(FLAG_FIGHT_ENGAGED):
        return []
    character.quest_flags.pop(FLAG_FIGHT_ENGAGED, None)
    return [
        "You break from the silt-heart surge — the echo-touched remnant still churns below the ferry stones."
    ]


def note_silt_heart_echo_defeated(character: CharacterState) -> list[str]:
    if not character.quest_flags.get(FLAG_FIGHT_ENGAGED):
        return []
    character.quest_flags.pop(FLAG_FIGHT_ENGAGED, None)
    return ["The remnant drags itself back under the silt. Catch your breath, then try again."]


def note_silt_heart_echo_victory(
    character: CharacterState, defeated_key: str | None, level_up
) -> list[str]:
    flags = character.quest_flags
    if not flags.get(FLAG_FIGHT_ENGAGED) or defeated_key != ECHO_TOUCHED_TEMPLATE:
        return []
    flags.pop(FLAG_FIGHT_ENGAGED, None)
    events = [
        "Steel ends the echo-touched scavenger — the silt-heart foams once, then stills.",
    ]
    return _settle(
        character,
        level_up,
        path="steel",
        path_flag=FLAG_STEEL,
        events=events,
    )


def _register_combat_hook() -> None:
    from .story_beat_common import StoryCombatHook, register_story_combat_hook

    register_story_combat_hook(
        StoryCombatHook(
            engaged_flag=FLAG_FIGHT_ENGAGED,
            location=RIVER,
            monster_key=ECHO_TOUCHED_TEMPLATE,
            on_flee=note_silt_heart_echo_fled,
            on_player_defeat=note_silt_heart_echo_defeated,
            on_victory=lambda c, lu: note_silt_heart_echo_victory(c, ECHO_TOUCHED_TEMPLATE, lu),
        )
    )


_register_combat_hook()