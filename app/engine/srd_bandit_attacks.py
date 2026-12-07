"""Bandit scimitar and light crossbow lines from the checked-in SRD extract."""

from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path

_PATH = Path(__file__).resolve().parents[2] / "data" / "srd" / "srd51_bandit_attacks.json"


@lru_cache(maxsize=1)
def bandit_attacks() -> dict:
    return json.loads(_PATH.read_text(encoding="utf-8"))


def bandit_light_crossbow() -> dict:
    return bandit_attacks()["light_crossbow"]


def bandit_scimitar() -> dict:
    return bandit_attacks()["scimitar"]
