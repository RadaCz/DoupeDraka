"""Forgotten Crypt open-intent: natural language → existing ScenePackage handlers.

Maps free-text onto sarcophagus inspect and echo-relic investigation.
Never rolls dice or mutates world state — only proposes interaction IDs.
"""

from __future__ import annotations

import re
from typing import Any

from .models import StructuredActionProposal

CRYPT = "The Forgotten Crypt"

_INSPECT = "crypt.inspect_sarcophagus"
_INVESTIGATE = "crypt.investigate_relic"

# Players often say coffin/rakev; chip copy says sarcophagus/sarkofág.
_INSPECT_RE = re.compile(
    r"(?:inspect|examine|search|prohléd|prohled|prozkoum|zkoum).{0,40}"
    r"(?:sarcophag|sarkof|coffin|rakev|rakvi|niche|hrob|hrobk|tomb|cracked)|"
    r"(?:sarcophag|sarkof|coffin|rakev|rakvi|niche|hrobk).{0,24}"
    r"(?:inspect|examine|prohléd|prohled|prozkoum)|"
    r"(?:look|kouk).{0,24}(?:at|na|over|inside|do|dovnitř|dovnitr).{0,24}"
    r"(?:sarcophag|sarkof|coffin|rakev|rakvi|niche|hrob|cracked)|"
    r"(?:open|otevř|otevr).{0,24}(?:sarcophag|sarkof|coffin|rakev|rakvi|hrob)",
    re.I,
)

_INVESTIGATE_RE = re.compile(
    r"(?:investigat|study|analyz|decipher|recall|claim|secure|disarm|"
    r"take|grab|pick\s*up|seber|zvedn|zved|"
    r"studuj|prozkoum|zanalyz|rozlušt|rozlust|"
    r"získat|ziskat|získám|ziskam|získej|ziskej|vezmu|vem).{0,40}"
    r"(?:relic|relik|echo|shard|střep|strep|útrž|utrz|ward|ochran)|"
    r"(?:history|investigation).{0,32}(?:relic|relik|ward|sarcophag|sarkof)|"
    r"(?:relic|relik|echo\s+shard|střep\s+ozvěny|strep\s+ozveny|"
    r"útržek\s+echa|utrzek\s+echa).{0,32}"
    r"(?:study|investigat|claim|secure|take|grab|studuj|prozkoum|vezmu|seber|získ)|"
    r"(?:study|investigat|prozkoum).{0,24}(?:the )?(?:wards|warding|ochran)",
    re.I,
)

_AMBIGUOUS_RE = re.compile(
    r"(?:něco (?:s |se )?(?:krypt|hrob|relik)|"
    r"zkusím (?:tu |tady )?(?:něco|neco)|"
    r"what should i do.{0,24}(?:crypt|relic|tomb)|"
    r"co (?:mám|mam) (?:udělat|udelat).{0,24}(?:krypt|hrob|relik))",
    re.I,
)

_NEGATE_RE = re.compile(
    r"(?:nechci|nebudu|don't|dont|do not|never|not).{0,40}"
    r"(?:inspect|prohléd|prohled|investigat|study|claim|touch|sahat)",
    re.I,
)


def _fold(text: str) -> str:
    return re.sub(r"\s+", " ", text.casefold()).strip()


def classify_crypt_approach(text: str) -> str | None:
    """Return inspect|investigate|ambiguous|None."""
    folded = _fold(text)
    if not folded:
        return None
    # A spear on the biers is spare gear, not the sarcophagus relic.
    if re.search(r"\b(?:biers?|már(?:y|ách|ami)|mar(?:y|ach|ami)|pohřební\s+lože|pohrebni\s+loze)\b", folded, re.I):
        return None
    if _NEGATE_RE.search(folded):
        return "ambiguous"

    if re.search(r"\bdetect magic\b|\bdetekc\w* magie\b|\bodhal\w* magii\b", folded) and re.search(r"ward|relic|sarcophag|ochran|relik|sarkof", folded):
        return "detect_magic"

    hits: list[str] = []
    if _INSPECT_RE.search(folded):
        hits.append("inspect")
    if _INVESTIGATE_RE.search(folded):
        hits.append("investigate")

    # Prefer the skill/claim step when both patterns fire (study the sarcophagus wards).
    if "investigate" in hits and "inspect" in hits:
        hits = [h for h in hits if h != "inspect"]

    if len(hits) > 1:
        return "ambiguous"
    if len(hits) == 1:
        return hits[0]
    if _AMBIGUOUS_RE.search(folded):
        return "ambiguous"
    return None


def crypt_open_intent_proposal(
    text: str,
    package: dict[str, Any],
    *,
    language: str = "en",
) -> StructuredActionProposal | None:
    if package.get("location_id") != CRYPT:
        return None

    approach = classify_crypt_approach(text)
    if approach is None:
        return None

    cs = language == "cs"
    interactions = {row["interaction_id"]: row for row in (package.get("interactions") or [])}
    id_by_approach = {
        "inspect": _INSPECT,
        "investigate": _INVESTIGATE,
        "detect_magic": "crypt.detect_magic_wards",
    }

    if approach == "ambiguous":
        options: list[str] = []
        if _INSPECT in interactions:
            options.append("prohlédnout sarkofág" if cs else "inspect the cracked sarcophagus")
        if _INVESTIGATE in interactions:
            options.append("prozkoumat echo relikvii" if cs else "study the echo relic")
        if not options:
            return StructuredActionProposal(
                interaction_id=None,
                normalized_action=text.strip(),
                narrative_only=True,
                confidence=0.3,
            )
        question = (
            "Co přesně chceš v kryptě zkusit: " + ", nebo ".join(options) + "?"
            if cs
            else "What exactly do you want to try in the crypt: " + ", or ".join(options) + "?"
        )
        return StructuredActionProposal(
            interaction_id=None,
            normalized_action=text.strip(),
            needs_clarification=True,
            clarification_question=question,
            confidence=0.45,
        )

    interaction_id = id_by_approach[approach]
    row = interactions.get(interaction_id)
    if not row:
        labels = {
            "inspect": (
                "Sarkofág už jsi prohlédl — teď studuj relikvii, nebo už je v batohu."
                if cs
                else "You've already inspected the sarcophagus — study the relic next, or it's already claimed."
            ),
            "detect_magic": ("Detect Magic teď na ochrany nelze použít." if cs else "Detect Magic is not available for these wards right now."),
            "investigate": (
                "Nejdřív prohlédni sarkofág, nebo je relikvie už získaná."
                if cs
                else "Inspect the sarcophagus first, or the echo relic is already claimed."
            ),
        }
        return StructuredActionProposal(
            interaction_id=None,
            normalized_action=text.strip(),
            needs_clarification=True,
            clarification_question=labels[approach],
            confidence=0.5,
        )

    intent_kind = "inspect" if approach == "inspect" else "cast" if approach == "detect_magic" else "skill"
    normalized = row.get("suggested_action_text") or text.strip()
    ability = None
    if approach == "investigate":
        for pattern, skill, action in (
            (r"\bhistory\b|histori", "History", "recall the relic's history"),
            (r"\barcana\b|arkan|arkán", "Arcana", "study the relic's arcane wards"),
            (r"\breligion\b|nábožen|nabozen", "Religion", "study the relic's burial ritual"),
            (r"\binvestigation\b|vyšetř|vysetr", "Investigation", "investigate the relic"),
        ):
            if re.search(pattern, _fold(text)):
                ability, normalized = skill, action
                break
    return StructuredActionProposal(
        interaction_id=interaction_id,
        normalized_action=normalized,
        ability=ability,
        intent_kind=intent_kind,
        confidence=0.88,
        target_refs=(),
    )
