"""Runtime load of the checked-in SRD extracts.

``data/srd/srd51_spells.json`` and ``data/srd/srd51_conditions_damage.json``
are the vocabulary the engine consults. The CI gates still read the same files.
"""

from __future__ import annotations

import json
import re
from functools import lru_cache
from pathlib import Path

_ROOT = Path(__file__).resolve().parents[2]
_SPELLS_PATH = _ROOT / "data" / "srd" / "srd51_spells.json"
_CONDITIONS_PATH = _ROOT / "data" / "srd" / "srd51_conditions_damage.json"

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


@lru_cache(maxsize=1)
def _spells() -> dict[str, dict]:
    payload = json.loads(_SPELLS_PATH.read_text(encoding="utf-8"))
    spells = payload.get("spells")
    if not isinstance(spells, dict):
        raise RuntimeError(f"{_SPELLS_PATH} has no spells object")
    return spells


@lru_cache(maxsize=1)
def _conditions_payload() -> dict:
    return json.loads(_CONDITIONS_PATH.read_text(encoding="utf-8"))


def srd_spell(name: str) -> dict | None:
    return _spells().get(_key(name))


def srd_spell_facts(name: str) -> dict | None:
    """Level, school, time, range, and duration from the extract. No mechanics."""
    spell = srd_spell(name)
    if not spell:
        return None
    return {
        "level": spell.get("level"),
        "school": spell.get("school"),
        "casting_time": spell.get("casting_time"),
        "range": spell.get("range"),
        "duration": spell.get("duration"),
    }


def srd_condition_ids() -> frozenset[str]:
    return frozenset(_conditions_payload().get("conditions", {}))


def srd_damage_type_ids() -> frozenset[str]:
    return frozenset(_conditions_payload().get("damage_types", {}))


def srd_condition_definition(condition_id: str) -> str | None:
    row = _conditions_payload().get("conditions", {}).get(condition_id)
    if not isinstance(row, dict):
        return None
    text = row.get("definition")
    return str(text) if text else None


def condition_id_allowed(condition_id: str) -> bool:
    return condition_id in srd_condition_ids() or condition_id in ENGINE_CONDITION_IDS


def require_condition_id(condition_id: str) -> None:
    if not condition_id_allowed(condition_id):
        raise UnknownConditionError(condition_id)
