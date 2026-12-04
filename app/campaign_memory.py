"""Campaign memory layering — short beats vs canonical long-term recall."""

from __future__ import annotations

from typing import Any

from .engine.models import CharacterState
from .journal_prose import sanitize_legacy_memory_text


def structured_campaign_recall(
    character: CharacterState,
    *,
    location: str | None = None,
    npc_id: str | None = None,
    limit: int = 12,
) -> list[dict[str, Any]]:
    """Read-only structured facts for ScenePackage / narrator (DM-3)."""
    from .campaign_facts import recall_campaign_facts

    return recall_campaign_facts(
        character,
        location=location,
        npc_id=npc_id,
        limit=limit,
    )


def effective_long_term_memory(character: CharacterState) -> str:
    """Canonical long-term text for the narrator (P2).

    Primary field: ``long_term_memory`` (archived journal + durable facts).
    Legacy payloads may only have ``memory_summary`` — used only when LTM is empty
    so old saves keep working without mixing mechanical legacy dumps into new LTM.
    """
    primary = (character.long_term_memory or "").strip()
    if primary:
        return primary
    return sanitize_legacy_memory_text(character.memory_summary or "")
