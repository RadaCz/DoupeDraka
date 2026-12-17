"""Open Intent shared engine helpers and hook allowlist (no location hook imports)."""

from __future__ import annotations

import re
from typing import Any

from app.engine.skill_challenges import social_skill_from_intent

# Mechanical allowlist — must match files under app/director/*_open_intent.py
OPEN_INTENT_HOOK_ALLOWLIST = frozenset(
    {
        "npc_open_intent.py",
        "cellar_open_intent.py",
        "bandit_open_intent.py",
        "corridor_open_intent.py",
        "market_open_intent.py",
        "shrine_open_intent.py",
        "crypt_open_intent.py",
        "river_open_intent.py",
        "vault_open_intent.py",
    }
)

OPEN_INTENT_HOOK_SUFFIX = "_open_intent.py"


def fold_open_intent_text(text: str) -> str:
    return re.sub(r"\s+", " ", text.casefold()).strip()


def classify_social_skill(text: str, package: dict[str, Any] | None = None) -> str | None:
    """Engine-owned social skills — do not duplicate verb vocab in location hooks."""
    del package
    return social_skill_from_intent(text)