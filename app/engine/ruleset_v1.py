"""Locked MVP ruleset scope (SRD 5.1 compatible). Etapa 3.

Mechanical outcomes are **not** defined here — only MVP boundaries and public summary.
Authority stack (SRD pin → Ruleset v1 → engine): ``docs/RULESET_AUTHORITY.md``.
Intentional house rules: ``design/GDD.md`` § CONTRADICTIONS.
"""

from __future__ import annotations

RULESET_EDITION = "SRD 5.1"
RULESET_LABEL = "DoupěDraka Ruleset v1"
# Chapter 1 expanded: L1–L5 (ASI at 4, Extra Attack / L3+ spells at 5).
MAX_MVP_LEVEL = 5

MVP_RACES: frozenset[str] = frozenset({"human", "elf", "dwarf", "halfling"})
MVP_CLASSES: frozenset[str] = frozenset({"fighter", "rogue", "cleric", "wizard"})

# Chapter One playtest tuning (L1 defaults via standard array + default kit).
# Wizard: +2 max HP (8→10) vs early Bell Warden / kobold swings; Fighter: default Dueling
# style in character_creation (AC 18 chain+shield, not 19 Defense); wizard cantrips always
# include Fire Bolt for cellar kobold range.
MVP_CHAPTER_ONE_L1_HP_BONUS: dict[str, int] = {"wizard": 2}


def race_mvp_playable(key: str) -> bool:
    return key in MVP_RACES


def class_mvp_playable(key: str) -> bool:
    return key in MVP_CLASSES


def validate_mvp_creation(race: str, character_class: str) -> None:
    if not race_mvp_playable(race):
        raise ValueError(
            f"Race '{race}' is reference-only in Ruleset v1. "
            f"Playable: {', '.join(sorted(MVP_RACES))}."
        )
    if not class_mvp_playable(character_class):
        raise ValueError(
            f"Class '{character_class}' is reference-only in Ruleset v1. "
            f"Playable: {', '.join(sorted(MVP_CLASSES))}."
        )


def public_summary() -> dict:
    from .engine_constants import XP_THRESHOLD

    return {
        "edition": RULESET_EDITION,
        "label": RULESET_LABEL,
        "max_level": MAX_MVP_LEVEL,
        "xp_per_level": XP_THRESHOLD,
        "mvp_races": sorted(MVP_RACES),
        "mvp_classes": sorted(MVP_CLASSES),
        "notes": (
            "Reference catalogs may list additional SRD entries; only mvp_* options "
            "are fully supported in chapter 1. Subclass and lineage picks are flavor text. "
            "L4: player assigns two Ability Score Improvement points (+2 one ability or +1 two; max 20). "
            "L5: Extra Attack (Fighter), Uncanny Dodge (Rogue), "
            "Destroy Undead / 3rd-level spells (Cleric/Wizard). "
            "Levels above 5 are locked."
        ),
    }
