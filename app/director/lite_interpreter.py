"""Scene-aware deterministic interpreter (Lite DM)."""

from __future__ import annotations

import re
from typing import Any

from app.engine.intent import AMBIGUOUS, UNKNOWN, parse_action_intent

from .aliases import match_interaction_ids
from .impossible import is_clearly_impossible
from .models import StructuredActionProposal

_CLARIFY_MULTI_EN = "Which do you mean: {labels}?"
_CLARIFY_MULTI_CS = "Které z toho myslíš: {labels}?"
_CLARIFY_AMBIGUOUS_EN = "Your action mixes conflicting goals — what do you want to do first?"
_CLARIFY_AMBIGUOUS_CS = "Ta akce míchá několik cílů — co chceš udělat jako první?"
_UNSUPPORTED_WORLD_EN = "That request is not possible in this world."
_UNSUPPORTED_WORLD_CS = "Tohle v tomto světě nejde."


def _exact_interaction_match(text: str, interactions: list[dict[str, Any]]) -> StructuredActionProposal | None:
    folded = re.sub(r"\s+", " ", text.casefold()).strip()
    for row in interactions:
        action = row.get("suggested_action_text")
        if action and re.sub(r"\s+", " ", action.casefold()).strip() == folded:
            return StructuredActionProposal(
                interaction_id=row["interaction_id"],
                normalized_action=action,
                confidence=1.0,
            )
    return None


def lite_interpret(
    text: str,
    package: dict[str, Any],
    *,
    language: str = "en",
) -> StructuredActionProposal | None:
    interactions = package.get("interactions") or []
    exact = _exact_interaction_match(text, interactions)
    if exact:
        return exact

    intent = parse_action_intent(text)
    if intent.kind not in (UNKNOWN, AMBIGUOUS) and not intent.needs_clarification:
        return StructuredActionProposal(
            interaction_id=None,
            normalized_action=text.strip(),
            intent_kind=intent.kind,
            confidence=intent.confidence,
        )

    cs = language == "cs"
    allowed = [row["interaction_id"] for row in interactions]
    hits = match_interaction_ids(text, allowed)
    if len(hits) > 1:
        labels = []
        by_id = {row["interaction_id"]: row for row in interactions}
        for iid, _ in hits[:3]:
            labels.append(by_id.get(iid, {}).get("label", iid))
        template = _CLARIFY_MULTI_CS if cs else _CLARIFY_MULTI_EN
        return StructuredActionProposal(
            interaction_id=None,
            normalized_action=text.strip(),
            needs_clarification=True,
            clarification_question=template.format(labels=", ".join(labels)),
            confidence=0.4,
        )
    if len(hits) == 1:
        iid, conf = hits[0]
        row = next(r for r in interactions if r["interaction_id"] == iid)
        action = row.get("suggested_action_text") or text.strip()
        return StructuredActionProposal(
            interaction_id=iid,
            normalized_action=action,
            confidence=conf,
        )

    if intent.kind == AMBIGUOUS:
        return StructuredActionProposal(
            interaction_id=None,
            normalized_action=text.strip(),
            needs_clarification=True,
            clarification_question=_CLARIFY_AMBIGUOUS_CS if cs else _CLARIFY_AMBIGUOUS_EN,
            confidence=intent.confidence,
        )
    if is_clearly_impossible(text):
        return StructuredActionProposal(
            interaction_id=None,
            normalized_action=text.strip(),
            unsupported=True,
            unsupported_message=_UNSUPPORTED_WORLD_CS if cs else _UNSUPPORTED_WORLD_EN,
        )
    return StructuredActionProposal(
        interaction_id=None,
        normalized_action=text.strip(),
        narrative_only=True,
        confidence=0.35,
    )