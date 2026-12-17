"""Chapter One Detect Magic — modeled utility with scene-specific outcomes."""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING, Callable

from .chapter_one_prep import (
    FLAG_DETECT_MAGIC_CHORUS_TIP,
    VAULT_LOCATION,
    chorus_prep_active,
    knows_detect_magic,
    spend_level_one_spell_slot,
)
from .crypt_relic import (
    CRYPT_LOCATION,
    FLAG_CLAIMED,
    FLAG_SARCOPHAGUS_INSPECTED,
    _grant_crypt_relic,
)
from .models import CharacterState, MonsterState

if TYPE_CHECKING:
    from .service import GameEngine


@dataclass(frozen=True)
class DetectMagicSceneResult:
    """Outcome of a Chapter One Detect Magic scene hook."""

    state_changed: bool
    events: list[str]
    effect_facts: dict
    monster: MonsterState | None = None
    level_up_facts: dict | None = None
    # When True, cast_spell must not spend a slot (denial or already resolved via interaction path).
    skip_slot_consumption: bool = False


def _generic_detect_magic_line() -> str:
    return (
        "Detect Magic (divination, concentration): within 30 feet you sense whether magic is present. "
        "Nothing in this stretch answers with a ward you can unravel right now."
    )


def resolve_detect_magic_scene(
    engine: GameEngine | None,
    character: CharacterState,
    action: str,
    *,
    level_up: Callable | None = None,
    consume_slot_inline: bool = False,
) -> DetectMagicSceneResult | None:
    """
    Apply a Chapter One scene effect for Detect Magic.

    When ``consume_slot_inline`` is True (open-intent interaction paths), spends a L1 slot here.
    When False (``cast_spell``), the caller spends the slot after a successful cast.
    """
    if character.in_combat or not knows_detect_magic(character):
        return None

    flags = character.quest_flags

    if character.location == CRYPT_LOCATION:
        # Echo Ward Detect Magic (accepted quest) before sarcophagus relic claim.
        from .echo_ward import (
            FLAG_ACCEPTED as ECHO_ACCEPTED,
            FLAG_STUDIED as ECHO_STUDIED,
            apply_echo_detect_magic_effect,
            echo_resolved,
        )

        if (
            flags.get(ECHO_ACCEPTED)
            and not flags.get(ECHO_STUDIED)
            and not echo_resolved(flags)
        ):
            if consume_slot_inline:
                ok, slot_line = spend_level_one_spell_slot(character)
                if not ok:
                    return DetectMagicSceneResult(
                        state_changed=False,
                        events=[slot_line],
                        effect_facts={"utility_effect": "detect_magic", "scene": "no_slot"},
                        skip_slot_consumption=True,
                    )
            else:
                slot_line = ""
            lines = list(apply_echo_detect_magic_effect(character))
            if not lines:
                return DetectMagicSceneResult(
                    state_changed=False,
                    events=["The Echo Ward no longer answers Detect Magic."],
                    effect_facts={"utility_effect": "detect_magic", "scene": "echo_ward_gone"},
                    skip_slot_consumption=True,
                )
            if slot_line:
                lines.append(slot_line)
            return DetectMagicSceneResult(
                state_changed=True,
                events=lines,
                effect_facts={
                    "utility_effect": "detect_magic",
                    "scene": "echo_ward",
                    "echo_studied": True,
                },
                skip_slot_consumption=consume_slot_inline,
            )

        if flags.get(FLAG_CLAIMED):
            return None
        if not flags.get(FLAG_SARCOPHAGUS_INSPECTED):
            return DetectMagicSceneResult(
                state_changed=False,
                events=["Inspect the cracked sarcophagus first — the relic wards are still hidden."],
                effect_facts={"utility_effect": "detect_magic", "scene": "crypt_blocked"},
                skip_slot_consumption=True,
            )
        if consume_slot_inline:
            ok, slot_line = spend_level_one_spell_slot(character)
            if not ok:
                return DetectMagicSceneResult(
                    state_changed=False,
                    events=[slot_line],
                    effect_facts={"utility_effect": "detect_magic", "scene": "no_slot"},
                    skip_slot_consumption=True,
                )
        else:
            slot_line = ""
        xp_grant = level_up
        if xp_grant is None and engine is not None:
            xp_grant = engine._grant_xp
        if xp_grant is None:
            return DetectMagicSceneResult(
                state_changed=False,
                events=["Detect Magic cannot settle the relic payout here."],
                effect_facts={"utility_effect": "detect_magic", "scene": "crypt_no_engine"},
                skip_slot_consumption=True,
            )
        grant = _grant_crypt_relic(character, action, xp_grant)
        lines = [
            "Detect Magic: the brittle wards flare as hollow shells — you slip the echo shard free "
            "without waking the burial shadow.",
        ]
        if slot_line:
            lines.append(slot_line)
        lines.extend(grant.events)
        return DetectMagicSceneResult(
            state_changed=True,
            events=lines,
            effect_facts={
                "utility_effect": "detect_magic",
                "scene": "crypt_relic",
                "relic_claimed": True,
            },
            level_up_facts=grant.level_up_facts,
        )

    if (
        character.location == VAULT_LOCATION
        and flags.get("vault_unlocked")
        and not chorus_prep_active(flags)
        and not flags.get(FLAG_DETECT_MAGIC_CHORUS_TIP)
    ):
        if consume_slot_inline:
            ok, slot_line = spend_level_one_spell_slot(character)
            if not ok:
                return DetectMagicSceneResult(
                    state_changed=False,
                    events=[slot_line],
                    effect_facts={"utility_effect": "detect_magic", "scene": "no_slot"},
                    skip_slot_consumption=True,
                )
        else:
            slot_line = ""
        flags[FLAG_DETECT_MAGIC_CHORUS_TIP] = True
        from app.campaign_facts import record_fact_for_quest_flag

        record_fact_for_quest_flag(character, FLAG_DETECT_MAGIC_CHORUS_TIP)
        lines = [
            "Detect Magic: aura lines crawl across the hanging bells — a staggered pulse you can brace for.",
            "Your first Bell Chorus Wisdom save in the pit will be easier (DC 11 instead of 13).",
        ]
        if slot_line:
            lines.append(slot_line)
        return DetectMagicSceneResult(
            state_changed=True,
            events=lines,
            effect_facts={
                "utility_effect": "detect_magic",
                "scene": "vault_bells",
                "chorus_tip": True,
            },
        )

    if character.location == VAULT_LOCATION and (
        chorus_prep_active(flags) or flags.get(FLAG_DETECT_MAGIC_CHORUS_TIP)
    ):
        return DetectMagicSceneResult(
            state_changed=False,
            events=["You already know the Bell Chorus rhythm — Detect Magic will not teach it twice."],
            effect_facts={"utility_effect": "detect_magic", "scene": "vault_redundant"},
            skip_slot_consumption=True,
        )

    return None


def detect_magic_generic_outcome() -> DetectMagicSceneResult:
    return DetectMagicSceneResult(
        state_changed=True,
        events=[_generic_detect_magic_line()],
        effect_facts={"utility_effect": "sense_magic", "range_ft": 30},
    )