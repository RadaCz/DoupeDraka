"""Validate StructuredActionProposal against ScenePackage."""

from __future__ import annotations

from typing import Any

from app.engine.models import CharacterState

from .models import StructuredActionProposal

_ALLOWED_APPROACHES = frozenset(
    {
        "inspect",
        "listen",
        "pry",
        "force",
        "find_support",
        "refuse_open",
        "ambiguous",
        "observe",
    }
)


def validate_proposal(
    proposal: StructuredActionProposal,
    package: dict[str, Any],
    character: CharacterState,
) -> StructuredActionProposal:
    if proposal.needs_clarification or proposal.unsupported or proposal.narrative_only:
        return proposal
    interactions = {row["interaction_id"]: row for row in package.get("interactions") or []}
    if proposal.interaction_id and proposal.interaction_id not in interactions:
        return StructuredActionProposal(
            interaction_id=None,
            normalized_action=proposal.normalized_action,
            unsupported=True,
            unsupported_message="That action is not available in this scene.",
        )

    object_ids = {
        str(row.get("object_id"))
        for row in (package.get("objects") or [])
        if row.get("object_id")
    }
    npc_ids = {
        str(row.get("npc_id"))
        for row in (package.get("npcs") or [])
        if row.get("npc_id")
    }
    allowed_refs = object_ids | npc_ids
    target_refs = tuple(ref for ref in proposal.target_refs if ref in allowed_refs)

    approach = proposal.approach if proposal.approach in _ALLOWED_APPROACHES else None

    item_reference = proposal.item_reference
    if item_reference:
        owned = {str(item) for item in (character.inventory or [])}
        if item_reference not in owned:
            # Do not invent inventory — drop the fake claim; mechanics stay engine-owned.
            item_reference = None

    if proposal.interaction_id:
        row = interactions[proposal.interaction_id]
        canonical = row.get("suggested_action_text") or proposal.normalized_action
        return StructuredActionProposal(
            interaction_id=proposal.interaction_id,
            normalized_action=canonical,
            intent_kind=proposal.intent_kind,
            target_refs=target_refs,
            approach=approach,
            item_reference=item_reference,
            ability=proposal.ability,
            confidence=proposal.confidence,
        )
    return StructuredActionProposal(
        interaction_id=None,
        normalized_action=proposal.normalized_action,
        intent_kind=proposal.intent_kind,
        target_refs=target_refs,
        approach=approach,
        item_reference=item_reference,
        ability=proposal.ability,
        confidence=proposal.confidence,
        needs_clarification=proposal.needs_clarification,
        clarification_question=proposal.clarification_question,
        narrative_only=proposal.narrative_only,
        narrative_hint=proposal.narrative_hint,
        unsupported=proposal.unsupported,
        unsupported_message=proposal.unsupported_message,
    )
