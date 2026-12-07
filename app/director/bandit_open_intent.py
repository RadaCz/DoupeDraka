"""Bandit Camp open-intent: natural language → ScenePackage skill challenges.

Maps player phrasing onto existing ``bandit.sneak_sentries`` /
``bandit.bluff_captain`` interactions. Never rolls dice or mutates world state.

Social free text preserves Deception / Persuasion / Intimidation so the engine
rolls the skill the player actually attempted (not a forced Bluff rename).
"""

from __future__ import annotations

import re
from typing import Any

from .models import StructuredActionProposal

BANDIT_CAMP = "The Bandit Camp"

_SNEAK_ID = "bandit.sneak_sentries"
_BLUFF_ID = "bandit.bluff_captain"

_ACTION_STEALTH = "sneak past the bandit sentries"
_ACTION_BLUFF = "bluff the bandit captain"
_ACTION_PERSUADE = "persuade the bandit captain"
_ACTION_INTIMIDATE = "intimidate the bandit captain"

# Stealth / slip past — verb layer (location context supplies the camp).
_STEALTH_VERB_RE = re.compile(
    r"(?:sneak|stealth|creep|slip|proklouzn|proplíž|propliz|plíž|pliz|"
    r"vyhnout|vyhn|avoid|tiše|tise|quietly|silent|"
    r"počk|pock|wait.{0,24}(?:guard|stráž|straz|hlíd|hlid)|"
    r"odvrátí zrak|odvrati zrak|look away|"
    r"mezi stany|between (?:the )?tents|"
    r"slab(?:é|e)? místo|weak(?:ness)?|"
    r"obejít|obejit|go around)",
    re.I,
)
_STEALTH_TARGET_RE = re.compile(
    r"(?:sentr|guard|patrol|watcher|hlídk|hlidk|stráž|straz|"
    r"bandit|tábor|tabor|camp|tent|nich|them|kolem|"
    r"lupič|lupi)",
    re.I,
)

# Social approaches — deception / persuasion / intimidation toward camp authority.
_SOCIAL_VERB_RE = re.compile(
    r"(?:bluff|lie|deceiv|oklam|lž|zlh|persuad|convinc|talk (?:my|our) way|"
    r"přesvěd|presved|domluv|intimid|threaten|zastraš|zastras|"
    r"pustil|let (?:us|me) (?:pass|through)|"
    r"vyjedn|negotiat|sweet.?talk|rychle domluv)",
    re.I,
)
_SOCIAL_TARGET_RE = re.compile(
    r"(?:captain|velitel|bandit|lupič|lupi|stráž|straz|guard|nich|them|ho|him|"
    r"tábor|tabor|camp)",
    re.I,
)
_DECEIVE_RE = re.compile(r"(?:bluff|lie|deceiv|oklam|lž|zlh|pretend|předstír|predstir)", re.I)
_INTIMIDATE_RE = re.compile(
    r"(?:intimid|threaten|zastraš|zastras|scare|frighten|vyděs|vydes|menac)",
    re.I,
)
_PERSUADE_RE = re.compile(
    r"(?:persuad|convinc|přesvěd|presved|domluv|negotiat|vyjedn|reason with|sweet.?talk)",
    re.I,
)

_NEGATE_RE = re.compile(
    r"(?:nechci|nebudu|don't|dont|do not|never|not).{0,40}"
    r"(?:sneak|plíž|pliz|bluff|přesvěd|presved|attack|boj)",
    re.I,
)
_AMBIGUOUS_CAMP_RE = re.compile(
    r"(?:něco (?:s |se )?(?:nimi|stráž|straz|tábor|tabor|nim)|"
    r"zkusím s (?:nimi|nimi|ním|nim)|"
    r"(?:do|try|zkus).{0,24}something.{0,40}(?:camp|bandit|guard|stráž|straz)|"
    r"what should i do.{0,24}(?:camp|bandit|guard)|"
    r"co (?:mám|mam) (?:udělat|udelat))",
    re.I,
)

# Class-power verbs that are not Bandit Camp skill challenges.
_CLASS_POWER_CLAIM_RE = re.compile(
    r"(?:channel divinity|turn undead|preserve life|action surge|second wind|"
    r"arcane recovery|sneak attack|"
    r"kanál božství|obrátit nemrtvé|zachovat život|výpad akce|druhý dech)",
    re.I,
)


def _fold(text: str) -> str:
    return re.sub(r"\s+", " ", text.casefold()).strip()


def classify_bandit_approach(text: str) -> str | None:
    """Return ``stealth``, ``social``, ``ambiguous``, or None outside camp skill intents."""
    folded = _fold(text)
    if not folded:
        return None

    if _NEGATE_RE.search(folded):
        return "ambiguous"

    stealth = bool(_STEALTH_VERB_RE.search(folded))
    # Pronoun-only stealth at camp: "proplížím se kolem nich" / "sneak past them"
    if stealth and not _STEALTH_TARGET_RE.search(folded):
        if any(tok in folded for tok in ("kolem", "past", "around", "mezi", "between")):
            stealth = True
        else:
            # Verb alone still binds in camp (ScenePackage location is Bandit Camp).
            stealth = True

    social = bool(_SOCIAL_VERB_RE.search(folded) and _SOCIAL_TARGET_RE.search(folded))
    # "přesvědčím ho" / "talk my way through" without naming captain — still social at camp.
    if not social and _SOCIAL_VERB_RE.search(folded):
        social = True

    if stealth and social:
        return "ambiguous"
    if stealth:
        return "stealth"
    if social:
        return "social"
    if _AMBIGUOUS_CAMP_RE.search(folded):
        return "ambiguous"
    return None


def classify_social_skill(text: str, package: dict[str, Any] | None = None) -> str:
    """Pick Deception, Persuasion, or Intimidation from wording + character skills."""
    folded = _fold(text)
    if _INTIMIDATE_RE.search(folded):
        return "Intimidation"
    if _DECEIVE_RE.search(folded):
        return "Deception"
    if _PERSUADE_RE.search(folded):
        return "Persuasion"

    # Generic talk-past: prefer a social skill the character is trained in.
    trained = {
        str(s)
        for s in ((package or {}).get("capabilities") or {}).get("skill_proficiencies") or []
    }
    for skill in ("Persuasion", "Deception", "Intimidation"):
        if skill in trained:
            return skill
    return "Persuasion"


def _social_action_for_skill(skill: str) -> str:
    if skill == "Intimidation":
        return _ACTION_INTIMIDATE
    if skill == "Deception":
        return _ACTION_BLUFF
    return _ACTION_PERSUADE


def bandit_open_intent_proposal(
    text: str,
    package: dict[str, Any],
    *,
    language: str = "en",
) -> StructuredActionProposal | None:
    if package.get("location_id") != BANDIT_CAMP:
        return None

    cs = language == "cs"
    folded = _fold(text)

    # DM honesty: do not map spent class powers onto camp skill chips.
    if _CLASS_POWER_CLAIM_RE.search(folded):
        caps = package.get("capabilities") or {}
        feats = caps.get("class_features") or {}
        return StructuredActionProposal(
            interaction_id=None,
            normalized_action=text.strip(),
            unsupported=True,
            unsupported_message=(
                "Tady teď nejde použít tu bojovou schopnost — zkus plížení, řeč, nebo boj."
                if cs
                else "That class power is not available for this camp approach — try stealth, talk, or a fight."
            ),
            confidence=0.7,
            # Surface whether Channel etc. is even ready, for validator/tests.
            ability=None,
            approach="observe",
            narrative_hint=(
                f"channel_ready={bool(feats.get('channel_divinity_available'))}"
            ),
        )

    approach = classify_bandit_approach(text)
    if approach is None:
        return None

    interactions = {row["interaction_id"]: row for row in (package.get("interactions") or [])}

    if approach == "ambiguous":
        options: list[str] = []
        if _SNEAK_ID in interactions:
            options.append("proplížit se kolem hlídek" if cs else "sneak past the sentries")
        if _BLUFF_ID in interactions:
            options.append("přesvědčit / oklamat / zastrašit velitele" if cs else "persuade, bluff, or intimidate the captain")
        if not options:
            return StructuredActionProposal(
                interaction_id=None,
                normalized_action=text.strip(),
                narrative_only=True,
                confidence=0.3,
            )
        question = (
            "Jak to chceš zkusit: " + ", nebo ".join(options) + "?"
            if cs
            else "How do you want to try: " + ", or ".join(options) + "?"
        )
        return StructuredActionProposal(
            interaction_id=None,
            normalized_action=text.strip(),
            needs_clarification=True,
            clarification_question=question,
            confidence=0.45,
            approach="ambiguous",
        )

    if approach == "stealth":
        row = interactions.get(_SNEAK_ID)
        if not row:
            question = (
                "Plížení už tady není k dispozici — zkus jiný přístup, nebo bojiště."
                if cs
                else "Sneaking past the sentries is no longer available — try another approach."
            )
            return StructuredActionProposal(
                interaction_id=None,
                normalized_action=text.strip(),
                needs_clarification=True,
                clarification_question=question,
                confidence=0.5,
                approach="observe",
            )
        return StructuredActionProposal(
            interaction_id=_SNEAK_ID,
            normalized_action=row.get("suggested_action_text") or _ACTION_STEALTH,
            intent_kind="skill",
            confidence=0.88,
            target_refs=(),
            approach="observe",
            ability="Stealth",
        )

    # social — preserve the skill the player attempted
    row = interactions.get(_BLUFF_ID)
    if not row:
        question = (
            "Vyjednávání s velitelem už tady není k dispozici — zkus plížení nebo boj."
            if cs
            else "Talking to the captain is no longer available — try stealth or combat."
        )
        return StructuredActionProposal(
            interaction_id=None,
            normalized_action=text.strip(),
            needs_clarification=True,
            clarification_question=question,
            confidence=0.5,
            approach="observe",
        )
    skill = classify_social_skill(text, package)
    return StructuredActionProposal(
        interaction_id=_BLUFF_ID,
        normalized_action=_social_action_for_skill(skill),
        intent_kind="skill",
        confidence=0.88,
        target_refs=(),
        approach="observe",
        ability=skill,
    )
