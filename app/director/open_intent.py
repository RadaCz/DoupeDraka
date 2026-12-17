"""Central Open Intent registry — single dispatcher for location/NPC hooks.

Owner rule: no new per-location ``*_open_intent.py`` modules without updating
``OPEN_INTENT_HOOK_ALLOWLIST`` in ``open_intent_engine.py`` (enforced by
``tools/agent_gates.py``).

Meaning and social-skill resolution use existing engine resolvers; hooks only
map phrasing → ScenePackage interaction proposals.
"""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

from .models import StructuredActionProposal
from .open_intent_engine import (  # noqa: F401 — public re-exports
    OPEN_INTENT_HOOK_ALLOWLIST,
    OPEN_INTENT_HOOK_SUFFIX,
    classify_social_skill,
    fold_open_intent_text,
)

SUNKEN_CORRIDOR = "The Sunken Corridor"

OpenIntentHook = Callable[..., StructuredActionProposal | None]


def _first_hook_proposal(
    hooks: tuple[OpenIntentHook, ...],
    text: str,
    package: dict[str, Any],
    *,
    language: str,
    inventory: list[str] | None,
) -> StructuredActionProposal | None:
    for hook in hooks:
        if hook is _cellar_hook:
            proposal = hook(text, package, language=language, inventory=inventory)
        else:
            proposal = hook(text, package, language=language)
        if proposal:
            return proposal
    return None


from .bandit_open_intent import bandit_open_intent_proposal  # noqa: E402
from .cellar_open_intent import cellar_open_intent_proposal as _cellar_hook  # noqa: E402
from .corridor_open_intent import corridor_open_intent_proposal  # noqa: E402
from .crypt_open_intent import crypt_open_intent_proposal  # noqa: E402
from .market_open_intent import market_open_intent_proposal  # noqa: E402
from .npc_open_intent import npc_open_intent_proposal  # noqa: E402
from .river_open_intent import river_open_intent_proposal  # noqa: E402
from .shrine_open_intent import shrine_open_intent_proposal  # noqa: E402
from .vault_open_intent import vault_open_intent_proposal  # noqa: E402

OPEN_INTENT_HOOKS_BEFORE_ENGINE_INTENT: tuple[OpenIntentHook, ...] = (
    _cellar_hook,
    bandit_open_intent_proposal,
    corridor_open_intent_proposal,
)

OPEN_INTENT_HOOKS_AFTER_ENGINE_INTENT: tuple[OpenIntentHook, ...] = (
    market_open_intent_proposal,
    shrine_open_intent_proposal,
    crypt_open_intent_proposal,
    river_open_intent_proposal,
    vault_open_intent_proposal,
)


def npc_open_intent_early(
    text: str,
    package: dict[str, Any],
    *,
    language: str,
) -> StructuredActionProposal | None:
    """NPC hook pass before location rules (corridor ambiguity + clarifications)."""
    npc_open = npc_open_intent_proposal(text, package, language=language)
    if npc_open and (npc_open.needs_clarification or package.get("location_id") == SUNKEN_CORRIDOR):
        return npc_open
    return None


def dispatch_open_intent_before_engine_intent(
    text: str,
    package: dict[str, Any],
    *,
    language: str,
    inventory: list[str] | None,
) -> StructuredActionProposal | None:
    return _first_hook_proposal(
        OPEN_INTENT_HOOKS_BEFORE_ENGINE_INTENT,
        text,
        package,
        language=language,
        inventory=inventory,
    )


def dispatch_open_intent_after_engine_intent(
    text: str,
    package: dict[str, Any],
    *,
    language: str,
    inventory: list[str] | None,
) -> StructuredActionProposal | None:
    return _first_hook_proposal(
        OPEN_INTENT_HOOKS_AFTER_ENGINE_INTENT,
        text,
        package,
        language=language,
        inventory=inventory,
    )


def npc_open_intent_late(
    text: str,
    package: dict[str, Any],
    *,
    language: str,
) -> StructuredActionProposal | None:
    return npc_open_intent_proposal(text, package, language=language)