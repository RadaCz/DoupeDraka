"""Validate StructuredActionProposal against ScenePackage."""

from __future__ import annotations

from typing import Any

from app.engine.models import CharacterState

from .models import StructuredActionProposal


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
    if proposal.interaction_id:
        row = interactions[proposal.interaction_id]
        canonical = row.get("suggested_action_text") or proposal.normalized_action
        return StructuredActionProposal(
            interaction_id=proposal.interaction_id,
            normalized_action=canonical,
            intent_kind=proposal.intent_kind,
            target_refs=proposal.target_refs,
            approach=proposal.approach,
            item_reference=proposal.item_reference,
            ability=proposal.ability,
            confidence=proposal.confidence,
        )
    return proposal