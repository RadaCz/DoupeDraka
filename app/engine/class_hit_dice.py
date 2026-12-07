"""Class Hit Die sizes from the checked-in SRD extract.

Short rest reads this module. It does not keep a second copy of the dice.
"""

from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path

_PATH = Path(__file__).resolve().parents[2] / "data" / "srd" / "srd51_class_hit_dice.json"


@lru_cache(maxsize=1)
def class_hit_dice() -> dict[str, int]:
    artifact = json.loads(_PATH.read_text(encoding="utf-8"))
    rows = artifact["classes"]
    return {key: int(row["sides"]) for key, row in rows.items()}


def class_hit_die(character_class: str) -> int:
    try:
        return class_hit_dice()[character_class]
    except KeyError as exc:
        raise KeyError(f"No SRD Hit Die for class {character_class!r}") from exc
