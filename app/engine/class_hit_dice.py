"""Class Hit Die sizes from the checked-in SRD extract.

Short rest reads this module. It does not keep a second copy of the dice.
"""

from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path

_PATH = Path(__file__).resolve().parents[2] / "data" / "srd" / "srd51_class_hit_dice.json"


@lru_cache(maxsize=1)
def _artifact() -> dict:
    return json.loads(_PATH.read_text(encoding="utf-8"))


@lru_cache(maxsize=1)
def class_hit_dice() -> dict[str, int]:
    rows = _artifact()["classes"]
    return {key: int(row["sides"]) for key, row in rows.items()}


def class_hit_die(character_class: str) -> int:
    try:
        return class_hit_dice()[character_class]
    except KeyError as exc:
        raise KeyError(f"No SRD Hit Die for class {character_class!r}") from exc


def short_rest_hit_die_rule() -> dict:
    """The short-rest paragraph. Maximum Hit Dice and the extra-die choice come from it."""
    rule = _artifact()["short_rest"]
    if rule.get("maximum") != "level":
        raise RuntimeError("SRD short rest does not set the Hit Dice maximum to the character's level")
    if not rule.get("additional_die_after_each_roll"):
        raise RuntimeError("SRD short rest does not allow another Hit Die after each roll")
    return rule


def hit_dice_maximum(level: int) -> int:
    short_rest_hit_die_rule()
    return max(0, int(level))


def spent_hit_dice(character) -> int:
    """Dice already rolled. Old saves are migrated in load_character_state."""
    spent = getattr(character, "hit_dice_spent", None)
    if spent is None:
        return 0
    return max(0, int(spent))


def hit_dice_remaining(character) -> int:
    return max(0, hit_dice_maximum(character.level) - spent_hit_dice(character))


def mark_hit_die_spent(character) -> int:
    character.hit_dice_spent = spent_hit_dice(character) + 1
    return hit_dice_remaining(character)


def restore_hit_dice(character) -> None:
    """A long rest returns every spent Hit Die.

    The short-rest quote says a long rest regains some dice and points at the
    next paragraph. That amount is not in the extract, so the rest still
    returns the whole pool, which is what the one-die short rest already did.
    """
    character.hit_dice_spent = 0


def hit_die_journal(character, sides: int) -> list[str]:
    remaining = hit_dice_remaining(character)
    maximum = hit_dice_maximum(character.level)
    lines = [
        f"Hit die: 1d{sides} + Constitution.",
        f"Hit Dice left: {remaining} of {maximum}.",
    ]
    if remaining > 0 and short_rest_hit_die_rule().get("additional_die_after_each_roll"):
        lines.append("You can spend another Hit Die.")
    return lines
