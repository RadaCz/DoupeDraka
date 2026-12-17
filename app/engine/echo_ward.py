"""Echo Ward — post–Green Hand adventure with a different conflict shape.

Magic, exploration, a crypt ward trap, class-relevant options, and a moral bind/silence
choice — not another brass smuggler ledger.
"""

from __future__ import annotations

import re
from typing import TYPE_CHECKING

from .chapter_one_progression import grant_idempotent_story_xp
from .models import CharacterState, TurnResult
from .story_beat_common import (
    StoryCombatHook,
    begin_story_combat,
    fold_action,
    one_shot_skill_check,
    register_story_combat_hook,
)

if TYPE_CHECKING:
    from .service import GameEngine

CRYPT = "The Forgotten Crypt"
SHRINE = "The Shrine of the Forgotten"

FLAG_OFFERED = "echo_ward_quest_offered"
FLAG_ACCEPTED = "echo_ward_quest_accepted"
FLAG_STUDIED = "echo_ward_studied"
FLAG_TRAP_DISARMED = "echo_ward_trap_disarmed"
FLAG_TRAP_TRIGGERED = "echo_ward_trap_triggered"
FLAG_BOUND = "echo_ward_bound"
FLAG_SILENCED = "echo_ward_silenced"
FLAG_COMPLETE = "echo_ward_complete"
FLAG_STUDY_FAILED = "echo_ward_study_failed"
FLAG_FIGHT_ENGAGED = "echo_ward_fight_engaged"
FLAG_STORY_XP = "story_xp_echo_ward_awarded"

ECHO_TEMPLATE = "shadow"
ECHO_XP = 60
STUDY_DC = 13
DISARM_DC = 14
BIND_DC = 12


def _folded(action: str) -> str:
    return fold_action(action)


def echo_resolved(flags: dict) -> bool:
    return bool(flags.get(FLAG_BOUND) or flags.get(FLAG_SILENCED) or flags.get(FLAG_COMPLETE))


def try_accept_echo_ward(character: CharacterState, action: str) -> TurnResult | None:
    if character.location != SHRINE or character.in_combat:
        return None
    flags = character.quest_flags
    if not flags.get(FLAG_OFFERED) or flags.get(FLAG_ACCEPTED) or flags.get(FLAG_COMPLETE):
        return None
    if not flags.get("green_hand_campaign_complete"):
        return None
    folded = _folded(action)
    if not (
        "caldus" in folded
        and re.search(r"\b(echo\s*ward|ward|crypt|bell\s+hum|restless)\b", folded)
    ):
        if not re.search(r"\b(accept|take).{0,24}echo\s*ward\b", folded):
            return None
    flags[FLAG_ACCEPTED] = True
    from app.campaign_facts import record_fact_for_quest_flag

    record_fact_for_quest_flag(character, FLAG_ACCEPTED)
    return TurnResult(
        action,
        [
            "Caldus names the Echo Ward: desecrated shrine brass woke a memory-haunt in the Forgotten Crypt.",
            "Study the ward, disarm its glyph trap, then bind the echo (keep the pain as warning) "
            "or silence it (erase the memory). Magic and careful hands matter — not hush gold.",
            "Travel to The Forgotten Crypt when ready.",
        ],
        True,
        costs_adventure_mana=False,
    )


def try_study_echo_ward(engine: GameEngine, character: CharacterState, action: str):
    if character.location != CRYPT or character.in_combat:
        return None
    flags = character.quest_flags
    if not flags.get(FLAG_ACCEPTED) or flags.get(FLAG_STUDIED) or echo_resolved(flags):
        return None
    folded = _folded(action)
    if not re.search(
        r"\b(study|investigate|examine|inspect|detect\s+magic|arcana|prozkoumej|prohledej)\b",
        folded,
    ):
        return None
    # Class / magic path softens DC.
    dc = STUDY_DC
    if character.character_class in {"wizard", "sorcerer", "warlock", "cleric", "bard"}:
        dc -= 2
    if re.search(r"\b(detect\s+magic|arcana)\b", folded):
        dc -= 1
    result = one_shot_skill_check(
        engine,
        character,
        action,
        skill="Investigation",
        dc=dc,
        challenge_id="echo_ward_study",
        fail_flag=FLAG_STUDY_FAILED,
        already_failed_lines=[
            "The ward glyphs already blurred under your first study — try disarming carefully or face the echo.",
        ],
        failure_lines=[
            "The brass echo resists study. You can still attempt to disarm the glyph trap or confront the haunt.",
        ],
        success_lines=[
            "You map the Echo Ward: a brass-fed haunt bound to a pressure glyph on the crypt floor.",
            "Disarm the trap before you bind or silence the echo — or trigger it and fight the shadow.",
        ],
    )
    skill = (result.save_facts or {}).get("skill") or {}
    if skill.get("success"):
        flags[FLAG_STUDIED] = True
    return result


def try_disarm_echo_trap(engine: GameEngine, character: CharacterState, action: str):
    if character.location != CRYPT or character.in_combat:
        return None
    flags = character.quest_flags
    if not flags.get(FLAG_ACCEPTED) or flags.get(FLAG_TRAP_DISARMED) or echo_resolved(flags):
        return None
    folded = _folded(action)
    if not re.search(
        r"\b(disarm|disable|sabotage|thieves['’]?\s*tools|pick|trap|glyph)\b",
        folded,
    ):
        return None
    dc = DISARM_DC
    if flags.get(FLAG_STUDIED):
        dc -= 2
    if any("thieves" in str(i).casefold() and "tool" in str(i).casefold() for i in (character.inventory or [])):
        dc -= 2
    if character.character_class == "rogue":
        dc -= 1
    check, success, lucky = engine.skill_check(character, "Dexterity", dc)
    # Use tools skill label if preferred — keep Dexterity for trap disable without thieves tools skill.
    skill_facts = {
        "skill": "Dexterity",
        "dc": dc,
        "total": check.total,
        "success": success,
        "challenge_id": "echo_ward_disarm",
    }
    if success:
        flags[FLAG_TRAP_DISARMED] = True
        return TurnResult(
            action,
            [
                f"Dexterity check: {check.total} vs DC {dc} — success.{lucky}",
                "The pressure glyph clicks safe. The Echo Ward still hums — bind or silence it.",
            ],
            True,
            save_facts={"skill": skill_facts},
            costs_adventure_mana=False,
        )
    flags[FLAG_TRAP_TRIGGERED] = True
    monster, spawn_events = begin_story_combat(
        character,
        template=ECHO_TEMPLATE,
        engaged_flag=FLAG_FIGHT_ENGAGED,
        lead="The glyph flares — a brass-fed shadow tears free from the crypt wall!",
    )
    return (
        TurnResult(
            action,
            [
                f"Dexterity check: {check.total} vs DC {dc} — failure.{lucky}",
                *spawn_events,
            ],
            True,
            save_facts={"skill": skill_facts},
            costs_adventure_mana=False,
        ),
        monster,
    )


def try_bind_echo(engine: GameEngine, character: CharacterState, action: str):
    if character.location != CRYPT or character.in_combat:
        return None
    flags = character.quest_flags
    if not flags.get(FLAG_ACCEPTED) or echo_resolved(flags):
        return None
    folded = _folded(action)
    if not re.search(r"\b(bind|preserve|keep|ward\s+the\s+echo|history)\b", folded):
        return None
    if not flags.get(FLAG_TRAP_DISARMED) and not flags.get(FLAG_TRAP_TRIGGERED):
        return TurnResult(
            action,
            ["The glyph trap still arms the floor — disarm it or risk triggering the haunt first."],
            False,
            costs_adventure_mana=False,
        )
    dc = BIND_DC
    if character.character_class in {"cleric", "paladin", "bard"}:
        dc -= 2
    if flags.get(FLAG_STUDIED):
        dc -= 1
    skill = "Religion" if character.character_class in {"cleric", "paladin"} else "History"
    result = one_shot_skill_check(
        engine,
        character,
        action,
        skill=skill,
        dc=dc,
        challenge_id="echo_ward_bind",
        fail_flag="echo_ward_bind_failed",
        already_failed_lines=["The echo already refused your binding — silence it or fight."],
        failure_lines=["The haunt slips your rite. Silence or steel may still end it."],
        success_lines=[
            "You bind the brass echo into a quiet ward — the pain remains as warning, not a weapon.",
            "Pilgrims will hear a soft brass hum and remember why shrine metal must not be fenced.",
        ],
    )
    skill_facts = (result.save_facts or {}).get("skill") or {}
    if skill_facts.get("success"):
        flags[FLAG_BOUND] = True
        events = list(result.events)
        events.extend(_complete_echo(character, engine._level_up, path="bound"))
        return TurnResult(
            action, events, True, save_facts=result.save_facts, costs_adventure_mana=False
        )
    return result


def try_silence_echo(engine: GameEngine, character: CharacterState, action: str):
    if character.location != CRYPT or character.in_combat:
        return None
    flags = character.quest_flags
    if not flags.get(FLAG_ACCEPTED) or echo_resolved(flags):
        return None
    folded = _folded(action)
    if not re.search(r"\b(silence|erase|destroy|banish|end\s+the\s+echo)\b", folded):
        return None
    if not flags.get(FLAG_TRAP_DISARMED) and not flags.get(FLAG_TRAP_TRIGGERED):
        return TurnResult(
            action,
            ["The glyph trap still arms the floor — disarm it or risk triggering the haunt first."],
            False,
            costs_adventure_mana=False,
        )
    dc = 12
    if character.character_class in {"wizard", "sorcerer", "warlock"}:
        dc -= 2
    skill = "Arcana" if character.character_class in {"wizard", "sorcerer", "warlock"} else "Intimidation"
    result = one_shot_skill_check(
        engine,
        character,
        action,
        skill=skill,
        dc=dc,
        challenge_id="echo_ward_silence",
        fail_flag="echo_ward_silence_failed",
        already_failed_lines=["The echo already refused silence — bind it or fight."],
        failure_lines=["The haunt laughs brass. Bind or steel may still end it."],
        success_lines=[
            "You silence the Echo Ward — the memory of desecrated brass goes dark.",
            "The crypt is quieter. Caldus will mourn the warning that will not be heard again.",
        ],
    )
    skill_facts = (result.save_facts or {}).get("skill") or {}
    if skill_facts.get("success"):
        flags[FLAG_SILENCED] = True
        events = list(result.events)
        events.extend(_complete_echo(character, engine._level_up, path="silenced"))
        return TurnResult(
            action, events, True, save_facts=result.save_facts, costs_adventure_mana=False
        )
    return result


def try_fight_echo(character: CharacterState, action: str):
    if character.location != CRYPT or character.in_combat:
        return None
    flags = character.quest_flags
    if not flags.get(FLAG_ACCEPTED) or echo_resolved(flags):
        return None
    folded = _folded(action)
    if not re.search(r"\b(attack|fight|strike|challenge|zaútoč|zautoc|bojuj)\b", folded):
        return None
    monster, events = begin_story_combat(
        character,
        template=ECHO_TEMPLATE,
        engaged_flag=FLAG_FIGHT_ENGAGED,
        lead="You call the brass haunt out — a shadow peels from the crypt niches.",
    )
    return TurnResult(action, events, True, costs_adventure_mana=False), monster


def _complete_echo(character: CharacterState, level_up, *, path: str) -> list[str]:
    flags = character.quest_flags
    if flags.get(FLAG_COMPLETE):
        return []
    flags[FLAG_COMPLETE] = True
    from app.campaign_facts import record_fact_for_quest_flag

    record_fact_for_quest_flag(character, FLAG_COMPLETE)
    for path_flag in (FLAG_BOUND, FLAG_SILENCED):
        if flags.get(path_flag):
            record_fact_for_quest_flag(character, path_flag)
    events, _, _ = grant_idempotent_story_xp(
        character,
        ECHO_XP,
        FLAG_STORY_XP,
        level_up,
        f"You gain {ECHO_XP} XP for resolving the Echo Ward ({path}).",
    )
    events.append("The Forgotten Crypt settles. The Green Hand brass war's magical wake is answered.")
    return events


def note_echo_fight_fled(character: CharacterState) -> list[str]:
    if not character.quest_flags.get(FLAG_FIGHT_ENGAGED):
        return []
    character.quest_flags.pop(FLAG_FIGHT_ENGAGED, None)
    return ["You break from the crypt haunt. The Echo Ward still waits — bind, silence, or fight again."]


def note_echo_fight_defeated(character: CharacterState) -> list[str]:
    if not character.quest_flags.get(FLAG_FIGHT_ENGAGED):
        return []
    character.quest_flags.pop(FLAG_FIGHT_ENGAGED, None)
    return ["The brass shadow leaves you broken. Recover, then return to bind, silence, or fight."]


def note_echo_fight_victory(character: CharacterState, defeated_key: str | None, level_up) -> list[str]:
    flags = character.quest_flags
    if character.location != CRYPT or not flags.get(FLAG_FIGHT_ENGAGED):
        return []
    if defeated_key != ECHO_TEMPLATE:
        return []
    flags.pop(FLAG_FIGHT_ENGAGED, None)
    flags[FLAG_SILENCED] = True
    events = [
        "The brass-fed shadow tears apart. The Echo Ward falls silent under steel.",
    ]
    events.extend(_complete_echo(character, level_up, path="fought"))
    return events


def try_echo_ward_arc(engine: GameEngine, character: CharacterState, action: str, monster):
    accept = try_accept_echo_ward(character, action)
    if accept is not None:
        return accept, monster
    study = try_study_echo_ward(engine, character, action)
    if study is not None:
        return study, monster
    disarm = try_disarm_echo_trap(engine, character, action)
    if disarm is not None:
        if isinstance(disarm, tuple):
            return disarm
        return disarm, monster
    bind = try_bind_echo(engine, character, action)
    if bind is not None:
        return bind, monster
    silence = try_silence_echo(engine, character, action)
    if silence is not None:
        return silence, monster
    fight = try_fight_echo(character, action)
    if fight is not None:
        return fight
    return None


register_story_combat_hook(
    StoryCombatHook(
        engaged_flag=FLAG_FIGHT_ENGAGED,
        location=CRYPT,
        monster_key=ECHO_TEMPLATE,
        on_flee=note_echo_fight_fled,
        on_player_defeat=note_echo_fight_defeated,
        on_victory=lambda c, lu: note_echo_fight_victory(c, ECHO_TEMPLATE, lu),
    )
)
