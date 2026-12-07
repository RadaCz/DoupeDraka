"""Validate StructuredActionProposal against ScenePackage."""

from __future__ import annotations

import re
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

_CLASS_POWER_CLAIM_RE = re.compile(
    r"(?:channel divinity|turn undead|preserve life|action surge|second wind|"
    r"arcane recovery|sneak attack|"
    r"kanál božství|obrátit nemrtvé|zachovat život|výpad akce|druhý dech)",
    re.I,
)

_KNOWN_SKILLS = frozenset(
    {
        "Athletics",
        "Acrobatics",
        "Sleight of Hand",
        "Stealth",
        "Arcana",
        "History",
        "Investigation",
        "Nature",
        "Religion",
        "Animal Handling",
        "Insight",
        "Medicine",
        "Perception",
        "Survival",
        "Deception",
        "Intimidation",
        "Performance",
        "Persuasion",
    }
)


def _capabilities_reject_class_power(
    proposal: StructuredActionProposal,
    package: dict[str, Any],
    character: CharacterState,
) -> StructuredActionProposal | None:
    """Reject free-text class-power claims the engine cannot honor in this scene."""
    text = f"{proposal.normalized_action} {proposal.narrative_hint or ''}"
    if not _CLASS_POWER_CLAIM_RE.search(text):
        return None
    # Bandit open-intent already marks unsupported; keep other scenes honest too.
    if proposal.unsupported:
        return proposal
    caps = package.get("capabilities") or {}
    feats = caps.get("class_features") or {}
    klass = (caps.get("character_class") or character.character_class or "").casefold()
    folded = text.casefold()
    if "channel" in folded or "turn undead" in folded or "preserve life" in folded:
        if klass != "cleric" or not feats.get("channel_divinity_available"):
            return StructuredActionProposal(
                interaction_id=None,
                normalized_action=proposal.normalized_action,
                unsupported=True,
                unsupported_message=(
                    "Channel Divinity is not available for this action right now."
                ),
                confidence=proposal.confidence,
            )
    if "action surge" in folded and (
        klass != "fighter" or not feats.get("action_surge_available")
    ):
        return StructuredActionProposal(
            interaction_id=None,
            normalized_action=proposal.normalized_action,
            unsupported=True,
            unsupported_message="Action Surge is not available for this action right now.",
            confidence=proposal.confidence,
        )
    if "second wind" in folded and (
        klass != "fighter" or not feats.get("second_wind_available")
    ):
        return StructuredActionProposal(
            interaction_id=None,
            normalized_action=proposal.normalized_action,
            unsupported=True,
            unsupported_message="Second Wind is not available for this action right now.",
            confidence=proposal.confidence,
        )
    if "arcane recovery" in folded and (
        klass != "wizard"
        or not (feats.get("arcane_recovery_available") and feats.get("arcane_recovery_ready"))
    ):
        return StructuredActionProposal(
            interaction_id=None,
            normalized_action=proposal.normalized_action,
            unsupported=True,
            unsupported_message="Arcane Recovery is not available for this action right now.",
            confidence=proposal.confidence,
        )
    return None


def validate_proposal(
    proposal: StructuredActionProposal,
    package: dict[str, Any],
    character: CharacterState,
) -> StructuredActionProposal:
    if proposal.needs_clarification or proposal.unsupported or proposal.narrative_only:
        # Still run capability honesty on unsupported class-power stubs.
        blocked = _capabilities_reject_class_power(proposal, package, character)
        return blocked or proposal

    blocked = _capabilities_reject_class_power(proposal, package, character)
    if blocked is not None:
        return blocked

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
    ability = proposal.ability if proposal.ability in _KNOWN_SKILLS else None

    item_reference = proposal.item_reference
    if item_reference:
        owned = {str(item) for item in (character.inventory or [])}
        if item_reference not in owned:
            # Do not invent inventory — drop the fake claim; mechanics stay engine-owned.
            item_reference = None

    if proposal.interaction_id:
        row = interactions[proposal.interaction_id]
        # Keep skill-specific Open Intent normalizations (persuade/intimidate/bluff).
        # Chip clicks without an ability field still use the catalog suggested text.
        if ability:
            canonical = proposal.normalized_action or row.get("suggested_action_text") or ""
        else:
            canonical = row.get("suggested_action_text") or proposal.normalized_action
        return StructuredActionProposal(
            interaction_id=proposal.interaction_id,
            normalized_action=canonical,
            intent_kind=proposal.intent_kind,
            target_refs=target_refs,
            approach=approach,
            item_reference=item_reference,
            ability=ability,
            confidence=proposal.confidence,
        )
    return StructuredActionProposal(
        interaction_id=None,
        normalized_action=proposal.normalized_action,
        intent_kind=proposal.intent_kind,
        target_refs=target_refs,
        approach=approach,
        item_reference=item_reference,
        ability=ability,
        confidence=proposal.confidence,
        needs_clarification=proposal.needs_clarification,
        clarification_question=proposal.clarification_question,
        narrative_only=proposal.narrative_only,
        narrative_hint=proposal.narrative_hint,
        unsupported=proposal.unsupported,
        unsupported_message=proposal.unsupported_message,
    )
