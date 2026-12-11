"""Class reference facts from pinned 5e-bits class rows (metadata only).

Playable mechanics remain in ``class_features.py`` / ``feature_resources.py``.
"""

from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache

from .catalog import ABILITY_ORDER
from .ruleset_v1 import MVP_CLASSES
from .srd_catalog import pinned_rows

_PIN_ABILITY_TO_ENGINE: dict[str, str] = {
    "str": "strength",
    "dex": "dexterity",
    "con": "constitution",
    "int": "intelligence",
    "wis": "wisdom",
    "cha": "charisma",
}
_ENGINE_ABILITY_SET = frozenset(ABILITY_ORDER)


@dataclass(frozen=True)
class ClassFactSpec:
    pin_index: str
    name: str
    hit_die: int
    saving_throw_proficiencies: tuple[str, ...]
    proficiency_choices_count: int
    classification: str = "pin_class"


@dataclass(frozen=True)
class ClassPinCoverageReport:
    pin_class_count: int
    mvp_class_count: int
    mvp_with_pin_facts: int
    non_mvp_pin_only: int


def _classes_by_index() -> dict[str, dict]:
    return {str(row.get("index") or ""): row for row in pinned_rows("classes")}


def _engine_ability_name(pin_index: str) -> str | None:
    key = str(pin_index or "").strip().casefold()
    if key in _ENGINE_ABILITY_SET:
        return key
    mapped = _PIN_ABILITY_TO_ENGINE.get(key)
    if mapped in _ENGINE_ABILITY_SET:
        return mapped
    return None


def _saving_throws(row: dict) -> tuple[str, ...]:
    profs = row.get("saving_throws")
    if not isinstance(profs, list):
        return ()
    out: list[str] = []
    for item in profs:
        if isinstance(item, dict) and item.get("index"):
            name = _engine_ability_name(str(item["index"]))
            if name:
                out.append(name)
    return tuple(out)


def resolve_class_facts_from_pin(class_index: str) -> ClassFactSpec | None:
    key = str(class_index or "").strip().casefold()
    row = _classes_by_index().get(key)
    if row is None:
        return None
    hit_die = row.get("hit_die")
    try:
        hd = int(hit_die) if hit_die is not None else 0
    except (TypeError, ValueError):
        hd = 0
    choices = row.get("proficiency_choices")
    choice_count = 0
    if isinstance(choices, list) and choices:
        first = choices[0]
        if isinstance(first, dict) and first.get("choose") is not None:
            choice_count = int(first["choose"])
    return ClassFactSpec(
        pin_index=key,
        name=str(row.get("name") or key),
        hit_die=hd,
        saving_throw_proficiencies=_saving_throws(row),
        proficiency_choices_count=choice_count,
    )


def class_saving_throw_proficiencies_from_pin(class_index: str) -> tuple[str, ...] | None:
    """Authoritative SRD saving-throw profs for playable classes (pin row)."""
    facts = resolve_class_facts_from_pin(class_index)
    if facts is None or not facts.saving_throw_proficiencies:
        return None
    return facts.saving_throw_proficiencies


@lru_cache(maxsize=1)
def compute_class_pin_coverage() -> ClassPinCoverageReport:
    pin_count = len(pinned_rows("classes"))
    mvp = tuple(MVP_CLASSES)
    with_pin = sum(1 for c in mvp if resolve_class_facts_from_pin(c) is not None)
    return ClassPinCoverageReport(
        pin_class_count=pin_count,
        mvp_class_count=len(mvp),
        mvp_with_pin_facts=with_pin,
        non_mvp_pin_only=pin_count - len(mvp),
    )