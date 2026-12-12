"""Runtime load of the pinned 5e-bits 2014 SRD dump.

The dump lives in ``data/srd/5e-bits-2014/`` at one upstream git SHA
(``/api/2014`` only). Spell beats and condition ids read this catalog.

``data/srd/srd51_conditions_damage.json`` stays the CI vocabulary lock for scans.
Runtime damage type records: ``srd_damage_facts`` + ``srd51_damage_type_hooks.json``.
"""

from __future__ import annotations

import json
import re
from functools import lru_cache
from pathlib import Path

_ROOT = Path(__file__).resolve().parents[2]
PIN_DIR = _ROOT / "data" / "srd" / "5e-bits-2014"
PIN_SHA = "7a36b5c14508eec72b9acfc804a485fed403cff6"

PIN_FILES = {
    "spells": "5e-SRD-Spells.json",
    "conditions": "5e-SRD-Conditions.json",
    "damage_types": "5e-SRD-Damage-Types.json",
    "equipment": "5e-SRD-Equipment.json",
    "races": "5e-SRD-Races.json",
    "classes": "5e-SRD-Classes.json",
    "monsters": "5e-SRD-Monsters.json",
    "magic_items": "5e-SRD-Magic-Items.json",
    "skills": "5e-SRD-Skills.json",
}

# Riders this engine applies that are not SRD appendix conditions.
# Keep in lockstep with tests/test_srd_extract_gate.py KNOWN_NON_SRD_CONDITION_IDS.
ENGINE_CONDITION_IDS = frozenset(
    {
        "advantage_next_attack",
        "dazed",
        "disadvantage_next_attack",
        "turned",
    }
)


class UnknownConditionError(ValueError):
    """``condition_id`` is neither an SRD appendix condition nor an engine rider."""


def _key(name: str) -> str:
    return re.sub(r"\s+", " ", name.strip()).casefold()


def pin_source() -> dict:
    return json.loads((PIN_DIR / "SOURCE.json").read_text(encoding="utf-8"))


@lru_cache(maxsize=None)
def pinned_rows(domain: str) -> tuple[dict, ...]:
    filename = PIN_FILES[domain]
    payload = json.loads((PIN_DIR / filename).read_text(encoding="utf-8"))
    if not isinstance(payload, list):
        raise RuntimeError(f"{filename} is not a 5e-bits list")
    return tuple(payload)


@lru_cache(maxsize=1)
def _spells_by_name() -> dict[str, dict]:
    return {_key(str(row.get("name") or "")): row for row in pinned_rows("spells")}


@lru_cache(maxsize=1)
def _by_index(domain: str) -> dict[str, dict]:
    return {str(row.get("index") or ""): row for row in pinned_rows(domain)}


def srd_spell(name: str) -> dict | None:
    return _spells_by_name().get(_key(name))


def _school(spell: dict) -> str | None:
    school = spell.get("school")
    if isinstance(school, dict):
        index = school.get("index")
        return str(index).casefold() if index else None
    if isinstance(school, str) and school:
        return school.casefold()
    return None


def srd_spell_facts(name: str) -> dict | None:
    """Level, school, time, range, and duration from the pin. No mechanics."""
    spell = srd_spell(name)
    if not spell:
        return None
    duration = str(spell.get("duration") or "")
    if spell.get("concentration") and not duration.casefold().startswith("concentration"):
        duration = f"Concentration, {duration}"
    return {
        "level": spell.get("level"),
        "school": _school(spell),
        "casting_time": spell.get("casting_time"),
        "range": spell.get("range"),
        "duration": duration,
        "concentration": bool(spell.get("concentration")),
    }


def srd_condition_ids() -> frozenset[str]:
    return frozenset(_by_index("conditions"))


def srd_damage_type_ids() -> frozenset[str]:
    from .srd_damage_facts import damage_type_ids

    return damage_type_ids()


def srd_condition_definition(condition_id: str) -> str | None:
    row = _by_index("conditions").get(condition_id)
    if not isinstance(row, dict):
        return None
    desc = row.get("desc")
    if isinstance(desc, list):
        text = " ".join(str(part) for part in desc).strip()
        return text or None
    if isinstance(desc, str) and desc.strip():
        return desc.strip()
    return None


def condition_id_allowed(condition_id: str) -> bool:
    return condition_id in srd_condition_ids() or condition_id in ENGINE_CONDITION_IDS


def require_condition_id(condition_id: str) -> None:
    if not condition_id_allowed(condition_id):
        raise UnknownConditionError(condition_id)
