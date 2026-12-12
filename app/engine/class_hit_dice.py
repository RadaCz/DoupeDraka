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
    from .srd_class_facts import resolve_class_facts_from_pin

    rows = _artifact()["classes"]
    out: dict[str, int] = {}
    for key, row in rows.items():
        pin = resolve_class_facts_from_pin(key)
        if pin is not None and pin.hit_die:
            out[key] = pin.hit_die
        else:
            out[key] = int(row["sides"])
    return out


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


def restore_hit_dice(character) -> list[str]:
    """Regain spent Hit Dice on a long rest. The count comes from the extract."""
    total = hit_dice_maximum(character.level)
    spent = spent_hit_dice(character)
    regain = hit_dice_regained_on_long_rest(total, spent)
    if regain <= 0:
        return []
    character.hit_dice_spent = spent - regain
    remaining = hit_dice_remaining(character)
    noun = "Hit Die" if regain == 1 else "Hit Dice"
    return [f"Long rest restores {regain} {noun}. Hit Dice left: {remaining} of {total}."]


def long_rest_hit_die_rule() -> dict:
    rule = _artifact()["long_rest"]
    if rule.get("regain_fraction") != "half" or int(rule.get("regain_minimum", 0)) != 1:
        raise RuntimeError("SRD long rest does not regain half the Hit Dice, minimum one")
    total = int(rule["example_total"])
    regained = int(rule["example_regained"])
    if total // 2 != regained:
        raise RuntimeError("SRD long-rest example is not half the pool")
    return rule


def hit_dice_regained_on_long_rest(total: int, spent: int) -> int:
    """Half the pool, at least one die, and never more than the dice that were spent.

    The extract's example is eight Hit Dice regaining four. A leftover half die
    is not a die, so the half is whole dice only.
    """
    rule = long_rest_hit_die_rule()
    if total <= 0 or spent <= 0:
        return 0
    cap = max(int(rule["regain_minimum"]), int(total) // 2)
    return min(int(spent), cap)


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
