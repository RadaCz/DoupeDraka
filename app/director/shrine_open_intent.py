"""Shrine of the Forgotten open-intent: natural language → existing ScenePackage handlers.

Maps free-text onto bandit-ledger briefing for Caldus (and future shrine chips).
Never rolls dice or mutates world state — only proposes interaction IDs.
"""

from __future__ import annotations

import re
from typing import Any

from .models import StructuredActionProposal

SHRINE = "The Shrine of the Forgotten"
_PRESENT_BANDIT_LEDGER = "shrine.present_bandit_ledger"

_CALDUS_RE = re.compile(r"caldus", re.I)
_LEDGER_TOPIC_RE = re.compile(
    r"(?:ledger|doklad|důkaz|dukaz|účetní|ucetni|accounting|"
    r"shrine goods|bandit.{0,16}ledger|lupič.{0,16}doklad)",
    re.I,
)
# Noun-phrase / telegraphic briefing (shorter than UI chip wording).
_PRESENT_LEDGER_NOUN_RE = re.compile(
    r"(?:brief|briefing|brífing|brifing|update|talk|promluv|mluv|zept|řekn|rekn|explain)|"
    r"(?:show|present|hand|give|dej|dám|dam|předlož|predloz|předám|predam|ukaz|ukaž|ukáž)",
    re.I,
)


def _fold(text: str) -> str:
    return re.sub(r"\s+", " ", text.casefold()).strip()


def classify_shrine_approach(text: str) -> str | None:
    """Return ``present_ledger`` when text targets Caldus bandit-ledger briefing."""
    folded = _fold(text)
    if not _CALDUS_RE.search(folded):
        return None
    if not _LEDGER_TOPIC_RE.search(folded):
        return None
    # Chip: "talk to Caldus about the bandit ledger" — accept telegraphic Caldus+ledger combos.
    if _PRESENT_LEDGER_NOUN_RE.search(folded):
        return "present_ledger"
    # "Caldus … ledger …" or "ledger … Caldus" without an explicit verb still counts.
    if re.search(r"caldus.{0,48}(?:bandit\s+)?ledger", folded):
        return "present_ledger"
    if re.search(r"(?:ledger|doklad|důkaz|dukaz).{0,48}caldus", folded):
        return "present_ledger"
    if re.search(r"(?:brief|briefing|brífing|brifing).{0,32}caldus.{0,48}(?:ledger|doklad)", folded):
        return "present_ledger"
    return None


def shrine_open_intent_proposal(
    text: str,
    package: dict[str, Any],
    *,
    language: str = "en",
) -> StructuredActionProposal | None:
    if package.get("location_id") != SHRINE:
        return None

    approach = classify_shrine_approach(text)
    if approach is None:
        return None

    interactions = {row["interaction_id"]: row for row in (package.get("interactions") or [])}
    if approach == "present_ledger":
        if _PRESENT_BANDIT_LEDGER not in interactions:
            cs = language == "cs"
            return StructuredActionProposal(
                interaction_id=None,
                normalized_action=text.strip(),
                needs_clarification=True,
                clarification_question=(
                    "Předložení banditského dokladu Caldusovi teď není dostupné."
                    if cs
                    else "Presenting the bandit ledger to Caldus is not available right now."
                ),
                confidence=0.4,
            )
        row = interactions[_PRESENT_BANDIT_LEDGER]
        canonical = (row.get("action") or "talk to Caldus about the bandit ledger").strip()
        return StructuredActionProposal(
            interaction_id=_PRESENT_BANDIT_LEDGER,
            normalized_action=canonical,
            confidence=0.92,
        )

    return None