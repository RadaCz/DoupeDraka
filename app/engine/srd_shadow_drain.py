"""Shadow Strength Drain from the checked-in SRD extract."""

from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path

_PATH = Path(__file__).resolve().parents[2] / "data" / "srd" / "srd51_shadow_strength_drain.json"


@lru_cache(maxsize=1)
def shadow_strength_drain() -> dict:
    return json.loads(_PATH.read_text(encoding="utf-8"))
