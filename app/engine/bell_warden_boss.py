"""Bell Warden chapter-one boss — two-phase encounter (Sprint AE-3)."""

from __future__ import annotations

from typing import TYPE_CHECKING

from .chapter_one_prep import chorus_prep_active, chorus_prep_sources, spend_chorus_prep
from .encounters import monster_template_key
from .saving_throws import SavingThrowRequest, format_saving_throw_lines

if TYPE_CHECKING:
    from .models import CharacterState, MonsterState
    from .service import GameEngine

MONSTER_KEY = "bell_warden"
COMBAT_FLAG_CHORUS_TRIGGERED = "bell_warden_chorus_triggered"
BELL_CHORUS_DC = 13
BELL_CHORUS_SOURCE_ID = "bell_warden_bell_chorus"
PHASE_I_LABEL = "The Silent Guardian"
PHASE_II_LABEL = "The Bell Chorus"
FLAG_SAGE_LORE = "sage_vault_toll_lore"


def clear_bell_warden_combat_state(character: CharacterState) -> None:
    character.combat_flags.pop(COMBAT_FLAG_CHORUS_TRIGGERED, None)


def _at_or_below_half_hp(monster: MonsterState) -> bool:
    threshold = max(1, monster.max_hp // 2)
    return monster.hp <= threshold


def maybe_bell_warden_phase_transition(
    engine: "GameEngine",
    character: CharacterState,
    monster: MonsterState,
) -> tuple[list[str], dict]:
    """Trigger phase II + Bell Chorus WIS save once when Warden reaches 50% HP."""
    if monster_template_key(monster) != MONSTER_KEY:
        return [], {}
    if character.combat_flags.get(COMBAT_FLAG_CHORUS_TRIGGERED):
        return [], {}
    if not _at_or_below_half_hp(monster):
        return [], {}

    character.combat_flags[COMBAT_FLAG_CHORUS_TRIGGERED] = True
    monster.boss_phase = 2

    events: list[str] = [
        f"Combat shift — {PHASE_II_LABEL}: the Bell Warden's shackled bells ring in a deafening chorus!",
        "The Silent Guardian gives way to a resonant assault — cover your ears and brace your will.",
    ]
    flags = character.quest_flags
    chorus_dc = BELL_CHORUS_DC
    prep_active = chorus_prep_active(flags)
    prep_sources = chorus_prep_sources(flags)
    if prep_active:
        chorus_dc = BELL_CHORUS_DC - 2

    if prep_active and len(prep_sources) > 1:
        events.append(
            "Prepared Bell Chorus rhythms align in your mind — Wisdom save "
            f"(DC {chorus_dc}) to keep your footing as the sound hits."
        )
    elif prep_active and "scribe" in prep_sources:
        events.append(
            "The freed scribe's chalk ticks flash in your mind — Wisdom save "
            f"(DC {chorus_dc}) to keep your footing as the Bell Chorus hits."
        )
    elif prep_active and "detect_magic" in prep_sources:
        events.append(
            "Detect Magic's aura-map of the bells flares — Wisdom save "
            f"(DC {chorus_dc}) to keep your footing as the Bell Chorus hits."
        )
    elif prep_active and "camp" in prep_sources:
        events.append(
            "The captain's stolen Chorus scrap ticks in your pack — Wisdom save "
            f"(DC {chorus_dc}) to keep your footing as the Bell Chorus hits."
        )
    elif prep_active:
        events.append(
            "Caldus's warning rings in your ears: the Bell Chorus has a rhythm — Wisdom save "
            f"(DC {chorus_dc}) to keep your footing as the sound hits."
        )
    elif flags.get(FLAG_SAGE_LORE):
        events.append(
            "Vault lore clicks into place: when the bells ring in unison, the echo tries to drown your focus — "
            "a Wisdom save will decide whether the chorus dazes you."
        )
    else:
        events.append(
            f"A wall of sound rolls from the pit — Wisdom save (DC {chorus_dc}) to keep your footing as the chorus hits."
        )

    request = SavingThrowRequest(
        ability="wisdom",
        dc=chorus_dc,
        source="monster ability",
        source_id=BELL_CHORUS_SOURCE_ID,
    )
    from .conditions import apply_dazed_on_failed_save

    result = engine.resolve_saving_throw(character, request)
    spent = spend_chorus_prep(flags)
    if len(spent) > 1:
        events.append("You steady yourself using every Bell Chorus tip you prepared.")
    elif "scribe" in spent:
        events.append("You steady yourself using the scribe's chalk rhythm.")
    elif "detect_magic" in spent:
        events.append("You steady yourself using the Detect Magic aura-map of the bells.")
    elif "camp" in spent:
        events.append("You steady yourself using the captain's stolen Chorus scrap.")
    elif "caldus" in spent:
        events.append("You steady yourself using Caldus's warning about the chorus rhythm.")
    events.extend(
        format_saving_throw_lines(
            result,
            context="Bell Chorus — Wisdom saving throw!",
        )
    )
    facts: dict = {"save": result.to_facts(), "boss_phase": 2, "bell_warden_phase": PHASE_II_LABEL}
    if result.success:
        events.append("You grit through the reverberation; your mind stays sharp.")
    else:
        events.extend(apply_dazed_on_failed_save(character, BELL_CHORUS_SOURCE_ID))

    # Record the actual engine roll through the same resolution stream used by
    # attacks, spells, and class-feature effects. class_facts remains available
    # to existing callers but is not a second path into the player-facing outcome.
    from .turn_resolution import beat_saving_throw

    beat = beat_saving_throw(result.to_facts(), character=character, monster=monster)
    if beat is not None:
        engine._record_resolution_beat(beat)

    return events, facts


def bell_warden_phase_label(monster: MonsterState) -> str:
    if monster_template_key(monster) != MONSTER_KEY:
        return ""
    if getattr(monster, "boss_phase", 1) >= 2:
        return PHASE_II_LABEL
    return PHASE_I_LABEL
