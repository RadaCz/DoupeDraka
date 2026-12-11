"""Bandit scimitar and light crossbow lines — runtime from pinned monster rows."""

from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path

from .srd_monster_traits import (
    resolve_monster_melee_strike_from_pin,
    resolve_monster_ranged_shot_from_pin,
)

_PATH = Path(__file__).resolve().parents[2] / "data" / "srd" / "srd51_bandit_attacks.json"


@lru_cache(maxsize=1)
def bandit_attacks() -> dict:
    return json.loads(_PATH.read_text(encoding="utf-8"))


def _merge_pin_with_extract(pin: dict | None, extract_key: str) -> dict:
    artifact = bandit_attacks()[extract_key]
    if pin is None:
        return artifact
    merged = dict(artifact)
    for key in merged:
        if key in {"quote", "source_pdf"}:
            continue
        if key in pin and pin[key] is not None:
            merged[key] = pin[key]
    return merged


def bandit_light_crossbow() -> dict:
    pin = resolve_monster_ranged_shot_from_pin("bandit", action_name_substring="crossbow")
    return _merge_pin_with_extract(pin, "light_crossbow")


def bandit_scimitar() -> dict:
    pin = resolve_monster_melee_strike_from_pin("bandit")
    return _merge_pin_with_extract(pin, "scimitar")