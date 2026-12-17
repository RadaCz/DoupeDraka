"""Echo Ward — post–Green Hand adventure with a different conflict shape.

Magic, exploration, a crypt ward trap, class-relevant options, and a moral bind/silence
choice — not another brass smuggler ledger.

SRD contract: Detect Magic requires knowing the spell and spending a 1st-level slot.
Mentioning a spell name alone never softens a skill DC. Inquire ≠ attempt.
"""

from __future__ import annotations

import re
from typing import TYPE_CHECKING

from .cellar_passage import carries_thieves_tools, knows_guidance, knows_mage_hand
from .chapter_one_prep import knows_detect_magic
from .chapter_one_progression import grant_idempotent_story_xp
from .concentration import EFFECT_GUIDANCE
from .models import CharacterState, TurnResult
from .spells import spell_is_castable
from .story_beat_common import (
    StoryCombatHook,
    begin_story_combat,
    fold_action,
    is_bind_inquiry,
    is_disarm_inquiry,
    is_fight_inquiry,
    is_investigation_inquiry,
    is_silence_inquiry,
    is_situation_inquiry,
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
FLAG_FOUGHT = "echo_ward_fought"
FLAG_COMPLETE = "echo_ward_complete"
FLAG_STUDY_FAILED = "echo_ward_study_failed"
FLAG_FIGHT_ENGAGED = "echo_ward_fight_engaged"
FLAG_STORY_XP = "story_xp_echo_ward_awarded"
FLAG_CHARM_SPENT = "echo_warning_charm_spent"
FLAG_DUST_STEALTH_READY = "muted_brass_stealth_ready"
FLAG_DUST_SPENT = "muted_brass_dust_spent"
FLAG_SHRINE_CHARM_BLESSING = "echo_charm_shrine_blessing"
FLAG_PILGRIM_HUSH_USED = "echo_pilgrim_hush_used"

ITEM_WARNING_CHARM = "Echo warning charm"
ITEM_MUTED_DUST = "Muted brass dust"

ECHO_TEMPLATE = "shadow"
ECHO_XP = 60
STUDY_DC = 13
DISARM_DC = 14
BIND_DC = 12
SILENCE_DC = 12


def _folded(action: str) -> str:
    return fold_action(action)


def echo_resolved(flags: dict) -> bool:
    return bool(
        flags.get(FLAG_BOUND)
        or flags.get(FLAG_SILENCED)
        or flags.get(FLAG_FOUGHT)
        or flags.get(FLAG_COMPLETE)
    )


FLAG_GREEN_HAND_ACCEPTED = "green_hand_quest_accepted"


def echo_campaign_rite_spells_active(flags: dict) -> bool:
    """Green Hand → Echo spine: ritual spells must survive level-up drift."""
    if flags.get(FLAG_COMPLETE):
        return False
    return bool(
        flags.get(FLAG_GREEN_HAND_ACCEPTED)
        or flags.get(FLAG_OFFERED)
        or flags.get(FLAG_ACCEPTED)
    )


def echo_ward_rite_spell_pins(character_class: str) -> tuple[str, ...]:
    if character_class == "wizard":
        return ("Detect Magic", "Guidance", "Mage Hand")
    if character_class == "cleric":
        return ("Guidance", "Detect Magic")
    return ()


def ensure_echo_ward_rite_spells(character: CharacterState, *, force: bool = False) -> None:
    """Pin Echo Ward ritual spells in book/prepared through campaign level-ups."""
    flags = character.quest_flags or {}
    if not force and not echo_campaign_rite_spells_active(flags):
        return
    klass = character.character_class
    pins = echo_ward_rite_spell_pins(klass)
    if not pins:
        return

    from .spells import (
        PREPARED_CASTERS,
        SPELLBOOK_CASTERS,
        _normalize_spell_name,
        spell_level,
        wizard_prepared_limit,
    )

    book = list(character.known_spells or [])
    if klass in SPELLBOOK_CASTERS:
        for name in pins:
            if name not in book:
                book.append(name)
        character.known_spells = book

    prepared = list(character.prepared_spells or [])
    pin_norms = {_normalize_spell_name(name) for name in pins}

    for name in pins:
        if klass in SPELLBOOK_CASTERS and name not in book:
            continue
        if name in prepared:
            continue
        if klass in PREPARED_CASTERS:
            prepared.insert(0, name)
        else:
            prepared.append(name)

    if klass in SPELLBOOK_CASTERS:
        cantrips = [n for n in prepared if (spell_level(n) or 0) == 0]
        leveled = [n for n in prepared if (spell_level(n) or 0) > 0]
        limit = wizard_prepared_limit(character)
        pinned = [n for n in leveled if _normalize_spell_name(n) in pin_norms]
        rest = [n for n in leveled if _normalize_spell_name(n) not in pin_norms]
        trimmed = list(pinned)
        for name in rest:
            if len(trimmed) >= limit:
                break
            trimmed.append(name)
        character.prepared_spells = cantrips + trimmed
    else:
        character.prepared_spells = prepared


def echo_detect_magic_eligible(character: CharacterState) -> bool:
    """True when Detect Magic can still reveal the Echo Ward (knows spell + L1 slot)."""
    if character.in_combat or character.location != CRYPT:
        return False
    flags = character.quest_flags or {}
    if not flags.get(FLAG_ACCEPTED) or flags.get(FLAG_STUDIED) or echo_resolved(flags):
        return False
    if not knows_detect_magic(character):
        return False
    return int((character.spell_slots or {}).get(1, 0) or 0) > 0


def _wants_detect_magic(folded: str) -> bool:
    """True for scene Detect Magic approaches — not bare ``cast Detect Magic`` (spell pipeline)."""
    if re.fullmatch(r"cast\s+detect\s+magic", folded):
        return False
    return bool(
        re.search(
            r"\b(detect\s+magic|detekc\w*\s+magie|reveal.{0,24}(?:ward|echo).{0,16}magic|"
            r"sense\s+magic.{0,24}(?:ward|echo))\b",
            folded,
        )
    )


def _wants_study_skill(folded: str) -> bool:
    return bool(
        re.search(
            r"\b(study|investigate|examine|inspect|arcana|prozkoumej|prohledej|vyšetř|vysetr)\b",
            folded,
        )
    )


def _wants_disarm(folded: str) -> bool:
    return bool(
        re.search(
            r"\b(disarm|disable|sabotage|thieves['’]?\s*tools|pick|trap|glyph|"
            r"mage\s+hand|zneškod|zneskod|odstran)\b",
            folded,
        )
    )


def _grant_unique_item(character: CharacterState, item: str) -> bool:
    inv = list(character.inventory or [])
    if any(str(i).casefold() == item.casefold() for i in inv):
        return False
    inv.append(item)
    character.inventory = inv
    return True


def apply_echo_detect_magic_effect(character: CharacterState) -> list[str]:
    """Scene outcome after Detect Magic already passed the spellcasting pipeline."""
    flags = character.quest_flags
    if not flags.get(FLAG_ACCEPTED) or flags.get(FLAG_STUDIED) or echo_resolved(flags):
        return []
    if character.location != CRYPT or character.in_combat:
        return []
    flags[FLAG_STUDIED] = True
    return [
        "Detect Magic: brass-fed necromantic auras crawl over a pressure glyph on the crypt floor — "
        "a haunt bound to memory, not coin.",
        "You map the Echo Ward fully. Disarm the glyph before you bind or silence the echo — "
        "or trigger it and fight the shadow.",
    ]


def apply_echo_detect_magic(
    character: CharacterState,
    action: str,
    *,
    consume_slot: bool = True,
) -> TurnResult | None:
    """Legacy name — scene effect only. Slot spend / preparation belong to cast_spell.

    ``consume_slot`` is ignored; callers that still spend inline must use chapter_one_prep
    before invoking this, or prefer ``engine._cast_spell(..., 'cast Detect Magic')``.
    """
    del consume_slot  # authority is the spellcasting pipeline
    if character.location != CRYPT or character.in_combat:
        return None
    flags = character.quest_flags
    if not flags.get(FLAG_ACCEPTED) or flags.get(FLAG_STUDIED) or echo_resolved(flags):
        return None
    if not knows_detect_magic(character):
        return TurnResult(
            action,
            ["You do not know Detect Magic — the Echo Ward's auras stay unread."],
            False,
            costs_adventure_mana=False,
        )
    events = apply_echo_detect_magic_effect(character)
    if not events:
        return None
    return TurnResult(
        action,
        events,
        True,
        save_facts={
            "spell": {
                "spell_name": "Detect Magic",
                "challenge_id": "echo_ward_detect_magic",
                "success": True,
            }
        },
        costs_adventure_mana=False,
    )


def _has_thieves_tools_training(character: CharacterState) -> bool:
    """SRD: tool checks need proficiency — Rogue training or Sleight of Hand as lockpick proxy."""
    if character.character_class == "rogue":
        return True
    return "Sleight of Hand" in (character.skill_proficiencies or [])


def try_pilgrim_hush_at_ledger(character: CharacterState, action: str) -> TurnResult | None:
    """Echo warning charm residue — Soft Ledger door/name, not a Nib potion discount."""
    if character.location != "The Soft Ledger Cut" or character.in_combat:
        return None
    flags = character.quest_flags
    if not flags.get(FLAG_SHRINE_CHARM_BLESSING) or flags.get(FLAG_PILGRIM_HUSH_USED):
        return None
    folded = _folded(action)
    if not re.search(r"\b(pilgrim\s+hush|hush-?sign|echo\s+charm|warning\s+charm)\b", folded):
        if not ("hush" in folded and "pilgrim" in folded):
            return None
    flags[FLAG_PILGRIM_HUSH_USED] = True
    flags["soft_ledger_pilgrim_door"] = True
    from app.campaign_facts import record_fact_for_quest_flag

    record_fact_for_quest_flag(character, "soft_ledger_pilgrim_door")
    return TurnResult(
        action,
        [
            "You give Caldus's pilgrim hush-sign. A Soft Ledger runner unbars a chalk side door — "
            "not a price cut, a path.",
            "They name a quiet pier contact who still moves river folk after Green Hand brass cooled — "
            "ask Mara about the pilgrim pier when you next need a safe crossing tip.",
            "The hush-sign is spent; the side door stays marked on your memory.",
        ],
        True,
        costs_adventure_mana=False,
    )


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
            "Study the ward (Investigation or Arcana), cast Detect Magic if you know it, "
            "disarm its glyph trap with care or Mage Hand, then bind the echo (keep the pain as warning) "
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
    if not (_wants_study_skill(folded) or _wants_detect_magic(folded)):
        return None

    subjects = ("echo", "ward", "glyph", "haunt", "brass")
    if is_investigation_inquiry(folded, subjects=subjects) and not _wants_detect_magic(folded):
        return TurnResult(
            action,
            [
                f"The brass-fed haunt cloaks its glyph in memory — a real study attempt is "
                f"Investigation or Arcana DC {STUDY_DC} (proficient −1). "
                "Cast Detect Magic if you know it, name studying the ward when you mean it, "
                "or probe the trap next."
            ],
            False,
            costs_adventure_mana=False,
        )
    if is_situation_inquiry(folded, subjects=subjects) and not _wants_detect_magic(folded):
        return TurnResult(
            action,
            [
                "The crypt hums with brass-fed memory. Studying the ward in earnest, "
                "casting Detect Magic (if you know it), or probing the floor glyph are real attempts — "
                "asking alone will not map the haunt.",
            ],
            False,
            costs_adventure_mana=False,
        )

    if _wants_detect_magic(folded):
        # Single authority: preparation, slots, and spell_facts via cast_spell.
        result, _ = engine._cast_spell(character, "cast Detect Magic", None)
        return result

    # Skill path — class opens different *skills*, not a blanket DC discount for casters.
    skill = "Arcana" if re.search(r"\b(arcana|arkan)\b", folded) else "Investigation"
    proficiencies = {str(s) for s in (character.skill_proficiencies or [])}
    if skill == "Arcana" and "Arcana" not in proficiencies and "Investigation" in proficiencies:
        skill = "Investigation"
    dc = STUDY_DC
    if skill in proficiencies:
        dc -= 1
    result = one_shot_skill_check(
        engine,
        character,
        action,
        skill=skill,
        dc=dc,
        challenge_id="echo_ward_study",
        fail_flag=FLAG_STUDY_FAILED,
        already_failed_lines=[
            "The ward glyphs already blurred under your first study — try disarming carefully or face the echo.",
        ],
        failure_lines=[
            "The brass echo resists study. You can still attempt to disarm the glyph trap, "
            "cast Detect Magic if you know it, or confront the haunt.",
        ],
        success_lines=[
            "You map the Echo Ward: a brass-fed haunt bound to a pressure glyph on the crypt floor.",
            "Disarm the trap before you bind or silence the echo — or trigger it and fight the shadow.",
        ],
    )
    skill_facts = (result.save_facts or {}).get("skill") or {}
    if skill_facts.get("success"):
        flags[FLAG_STUDIED] = True
    return result


def try_disarm_echo_trap(engine: GameEngine, character: CharacterState, action: str):
    if character.location != CRYPT or character.in_combat:
        return None
    flags = character.quest_flags
    if not flags.get(FLAG_ACCEPTED) or flags.get(FLAG_TRAP_DISARMED) or echo_resolved(flags):
        return None
    folded = _folded(action)
    if not _wants_disarm(folded):
        return None

    subjects = ("trap", "glyph", "ward", "echo", "floor")
    if is_disarm_inquiry(folded, subjects=subjects):
        dc = DISARM_DC
        if flags.get(FLAG_STUDIED):
            dc -= 2
        studied_note = (
            " Studying the ward already shaved the DC." if flags.get(FLAG_STUDIED) else ""
        )
        return TurnResult(
            action,
            [
                f"The pressure glyph arms the crypt floor — a real disarm attempt is DC {dc} "
                f"(thieves' tools −2, Mage Hand Dexterity with advantage).{studied_note} "
                "Name disarming the trap when you mean it, or bind/silence once it is safe."
            ],
            False,
            costs_adventure_mana=False,
        )
    if is_situation_inquiry(folded, subjects=subjects):
        studied = (
            "The pressure glyph sits mid-floor — studied lines show where a pick or Mage Hand can lift the plate."
            if flags.get(FLAG_STUDIED)
            else "A pressure glyph waits under brass dust. Asking about it is not disarming it."
        )
        return TurnResult(action, [studied], False, costs_adventure_mana=False)

    wants_mage_hand = bool(re.search(r"\bmage\s+hand\b|spectral\s+hand|kouzeln", folded))
    wants_tools = bool(
        re.search(r"\bthieves['’]?\s*tools\b|\blockpick|\bpick\s+(?:the\s+)?(?:lock|glyph|trap)\b", folded)
        or ("thieves" in folded and "tool" in folded)
    )
    prepend: list[str] = []

    if wants_mage_hand:
        if not knows_mage_hand(character) and not spell_is_castable(character, "Mage Hand"):
            return TurnResult(
                action,
                ["You do not know Mage Hand — the glyph stays underfoot."],
                False,
                costs_adventure_mana=False,
            )
        # Real Mage Hand: cast (or reuse ready cantrip) → Dexterity check with advantage.
        if not character.quest_flags.get("mage_hand_ready"):
            cast_result, _ = engine._cast_spell(character, "cast Mage Hand", None)
            if not cast_result.state_changed:
                return cast_result
            prepend.extend(cast_result.events)
        dc = DISARM_DC
        skill = "Dexterity"
        approach = "mage_hand"
    elif wants_tools:
        if not carries_thieves_tools(character):
            return TurnResult(
                action,
                ["You need thieves' tools in hand to pick the glyph plate that way."],
                False,
                costs_adventure_mana=False,
            )
        if not _has_thieves_tools_training(character):
            return TurnResult(
                action,
                [
                    "You carry thieves' tools but lack training with them — "
                    "try a careful Dexterity disarm, Mage Hand, or find another way.",
                ],
                False,
                costs_adventure_mana=False,
            )
        dc = DISARM_DC - 2
        skill = "Sleight of Hand"
        approach = "thieves_tools"
    else:
        dc = DISARM_DC
        skill = "Dexterity"
        approach = "dexterity"

    if flags.get(FLAG_STUDIED):
        dc -= 2

    check, success, lucky = engine.skill_check(character, skill, dc)
    skill_facts = {
        "skill": skill,
        "dc": dc,
        "total": check.total,
        "success": success,
        "challenge_id": "echo_ward_disarm",
        "approach": approach,
    }
    if success:
        flags[FLAG_TRAP_DISARMED] = True
        lead = {
            "mage_hand": "Mage Hand lifts the pressure plate clear of the brass pins.",
            "thieves_tools": "Trained thieves' tools click the glyph pins safe.",
            "dexterity": "Careful fingers still the pressure glyph.",
        }[approach]
        return TurnResult(
            action,
            [
                *prepend,
                f"{skill} check: {check.total} vs DC {dc} — success.{lucky}",
                lead,
                "The Echo Ward still hums — bind or silence it.",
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
        engine=engine,
    )
    return (
        TurnResult(
            action,
            [
                *prepend,
                f"{skill} check: {check.total} vs DC {dc} — failure.{lucky}",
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

    subjects = ("echo", "ward", "bind", "haunt", "brass", "history")
    if is_bind_inquiry(folded, subjects=subjects):
        dc = BIND_DC
        if flags.get(FLAG_STUDIED):
            dc -= 1
        studied_note = (
            " Studying the ward already shaved the DC." if flags.get(FLAG_STUDIED) else ""
        )
        trap_note = (
            " Disarm the glyph trap first — the floor still arms."
            if not flags.get(FLAG_TRAP_DISARMED) and not flags.get(FLAG_TRAP_TRIGGERED)
            else ""
        )
        return TurnResult(
            action,
            [
                f"The brass echo answers a binding rite, not idle questions — a real attempt is "
                f"Religion or History DC {dc} (cleric/paladin lean Religion; Guidance blesses once "
                f"you mean it).{studied_note}{trap_note} "
                "Name binding the echo when you are ready, or silence it instead."
            ],
            False,
            costs_adventure_mana=False,
        )

    if not flags.get(FLAG_TRAP_DISARMED) and not flags.get(FLAG_TRAP_TRIGGERED):
        return TurnResult(
            action,
            ["The glyph trap still arms the floor — disarm it or risk triggering the haunt first."],
            False,
            costs_adventure_mana=False,
        )

    wants_guidance = bool(re.search(r"\bguidance\b|veden", folded))
    prepend: list[str] = []
    if wants_guidance:
        if not knows_guidance(character) and not spell_is_castable(character, "Guidance"):
            return TurnResult(
                action,
                ["You do not know Guidance — the binding rite waits without that blessing."],
                False,
                costs_adventure_mana=False,
            )
        # Existing concentration Guidance — cast if needed; skill_check consumes the d4.
        if character.concentration_effect != EFFECT_GUIDANCE:
            cast_result, _ = engine._cast_spell(character, "cast Guidance", None)
            if not cast_result.state_changed:
                return cast_result
            prepend.extend(cast_result.events)

    dc = BIND_DC
    if flags.get(FLAG_STUDIED):
        dc -= 1

    skill = "Religion" if character.character_class in {"cleric", "paladin"} else "History"
    if re.search(r"\breligion\b|nábožen|nabozen", folded):
        skill = "Religion"
    elif re.search(r"\bhistory\b|histori", folded):
        skill = "History"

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
    if prepend:
        result = TurnResult(
            action,
            [*prepend, *result.events],
            result.state_changed,
            save_facts=result.save_facts,
            costs_adventure_mana=False,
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

    subjects = ("echo", "ward", "silence", "haunt", "brass", "memory")
    if is_silence_inquiry(folded, subjects=subjects):
        dc = SILENCE_DC
        if flags.get(FLAG_STUDIED):
            dc -= 1
        studied_note = (
            " Studying the ward already shaved the DC." if flags.get(FLAG_STUDIED) else ""
        )
        trap_note = (
            " Disarm the glyph trap first — the floor still arms."
            if not flags.get(FLAG_TRAP_DISARMED) and not flags.get(FLAG_TRAP_TRIGGERED)
            else ""
        )
        return TurnResult(
            action,
            [
                f"Erasing the haunt takes nerve or spell-savvy — a real silence attempt is "
                f"Arcana or Intimidation DC {dc} (arcane casters lean Arcana).{studied_note}{trap_note} "
                "Name silencing the echo when you mean it, or bind the memory instead."
            ],
            False,
            costs_adventure_mana=False,
        )

    if not flags.get(FLAG_TRAP_DISARMED) and not flags.get(FLAG_TRAP_TRIGGERED):
        return TurnResult(
            action,
            ["The glyph trap still arms the floor — disarm it or risk triggering the haunt first."],
            False,
            costs_adventure_mana=False,
        )
    dc = SILENCE_DC
    if flags.get(FLAG_STUDIED):
        dc -= 1
    skill = "Arcana" if character.character_class in {"wizard", "sorcerer", "warlock"} else "Intimidation"
    if re.search(r"\barcana\b|arkan", folded):
        skill = "Arcana"
    elif re.search(r"\bintimidation\b|zastraš|zastras", folded):
        skill = "Intimidation"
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


def try_fight_echo(engine: GameEngine, character: CharacterState, action: str):
    if character.location != CRYPT or character.in_combat:
        return None
    flags = character.quest_flags
    if not flags.get(FLAG_ACCEPTED) or echo_resolved(flags):
        return None
    folded = _folded(action)
    if not re.search(r"\b(attack|fight|strike|challenge|zaútoč|zautoc|bojuj)\b", folded):
        return None

    subjects = ("echo", "ward", "haunt", "brass", "shadow", "glyph")
    if is_fight_inquiry(folded, subjects=subjects):
        trap_note = (
            " Disarm the glyph trap first or you may trigger the haunt mid-fight."
            if not flags.get(FLAG_TRAP_DISARMED) and not flags.get(FLAG_TRAP_TRIGGERED)
            else ""
        )
        cls = (character.character_class or "").casefold()
        if cls in {"fighter", "barbarian"}:
            class_note = (
                " Martial training favors a straight challenge once the floor glyph is safe."
            )
        elif cls == "rogue":
            class_note = (
                " Rogues often disarm first — then Sneak Attack when the shadow tears free."
            )
        elif cls in {"cleric", "paladin"}:
            class_note = (
                " Binding preserves a pilgrim warning — steel is blunt mercy if you must."
            )
        elif cls == "wizard":
            class_note = " Study or silence the ward with spells; steel still ends the haunt if you commit."
        else:
            class_note = ""
        return TurnResult(
            action,
            [
                f"The brass haunt will answer steel as well as rite — a real fight means "
                f"calling the shadow out (attack or challenge the echo in the crypt).{trap_note}"
                f"{class_note} Bind or silence the ward instead if you want a quieter end."
            ],
            False,
            costs_adventure_mana=False,
        )

    monster, events = begin_story_combat(
        character,
        template=ECHO_TEMPLATE,
        engaged_flag=FLAG_FIGHT_ENGAGED,
        lead="You call the brass haunt out — a shadow peels from the crypt niches.",
        engine=engine,
    )
    return TurnResult(action, events, True, costs_adventure_mana=False), monster


def _complete_echo(character: CharacterState, level_up, *, path: str) -> list[str]:
    flags = character.quest_flags
    if flags.get(FLAG_COMPLETE):
        return []
    flags[FLAG_COMPLETE] = True
    from app.campaign_facts import record_fact_for_quest_flag

    record_fact_for_quest_flag(character, FLAG_COMPLETE)
    for path_flag in (FLAG_BOUND, FLAG_SILENCED, FLAG_FOUGHT):
        if flags.get(path_flag):
            record_fact_for_quest_flag(character, path_flag)
    events, _, _ = grant_idempotent_story_xp(
        character,
        ECHO_XP,
        FLAG_STORY_XP,
        level_up,
        f"You gain {ECHO_XP} XP for resolving the Echo Ward ({path}).",
    )
    if path == "bound":
        if _grant_unique_item(character, ITEM_WARNING_CHARM):
            events.append(
                f"A cool {ITEM_WARNING_CHARM} settles in your pack — "
                "pilgrims and merchants who fear Green Hand brass recognize the warning."
            )
    elif path == "silenced":
        if _grant_unique_item(character, ITEM_MUTED_DUST):
            events.append(
                f"{ITEM_MUTED_DUST} sifts into a vial — useful hush for a market stall, "
                "but Caldus will feel the missing warning."
            )
    else:
        # Fought path still silences; no charm, smaller steel residue via flag already set.
        if _grant_unique_item(character, ITEM_MUTED_DUST):
            events.append(
                f"Scraped {ITEM_MUTED_DUST} clings to your blade — the haunt ended in steel, not rite."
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
    flags[FLAG_FOUGHT] = True
    events = [
        "The brass-fed shadow tears apart. The Echo Ward falls silent under steel.",
    ]
    events.extend(_complete_echo(character, level_up, path="fought"))
    return events


def try_echo_ward_arc(engine: GameEngine, character: CharacterState, action: str, monster):
    hush = try_pilgrim_hush_at_ledger(character, action)
    if hush is not None:
        return hush, monster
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
    fight = try_fight_echo(engine, character, action)
    if fight is not None:
        if isinstance(fight, tuple):
            return fight
        return fight, monster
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
