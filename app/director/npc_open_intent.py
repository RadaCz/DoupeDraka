"""Open Intent Phase 3 — natural NPC talk mapped to ScenePackage interactions.

Propose-only: detects talk/ask/warn/negotiate toward a known Chapter One NPC,
binds to an available talk/quest interaction when that NPC is present, and
clarifies (without mutating the world) when the NPC is absent or the ask is vague.
"""

from __future__ import annotations

import re
from typing import Any

from .models import StructuredActionProposal

# Canonical roster: match tokens → npc_id + human home label for clarifications.
_NPC_ROSTER: tuple[tuple[str, tuple[str, ...], str], ...] = (
    ("mara", ("mara", "mary", "marou", "mare", "maru", "maro"), "The Sunken Corridor"),
    ("caldus", ("caldus", "calduse", "caldusem", "caldusa", "caldusovi"), "The Shrine of the Forgotten"),
    ("nib", ("nib", "niba", "nibem", "nibovi"), "The Goblin Market"),
)

_TALK_VERB_RE = re.compile(
    r"(?:talk|speak|ask|tell|warn|advise|negotiat|persuad|convinc|"
    r"mluv|promluv|zept|rek|rict|rekn|presved|varuj|porad|"
    r"vyjedn|domluv|chci\s+(?:si\s+)?(?:promluvit|mluvit)|"
    r"i(?:'|’)d like to (?:talk|ask)|want (?:to )?(?:ask|talk|hear)|"
    r"remember|recall|pamatu|vzpom)",
    re.I,
)

_AMBIGUOUS_NPC_RE = re.compile(
    r"(?:neco (?:s |se )?(?:mar|cald|nib)|"
    r"co (?:mam) (?:rict|rici|reknout).{0,16}(?:mar|cald|nib)|"
    r"something (?:with|about) (?:mara|caldus|nib)|"
    r"what (?:should|do) i (?:say|ask).{0,24}(?:mara|caldus|nib))",
    re.I,
)

_NEGATE_RE = re.compile(
    r"(?:nechci|nebudu|don't|dont|do not|never|not).{0,40}"
    r"(?:talk|speak|ask|mluv|zept|warn|varuj)",
    re.I,
)


_DIACRITIC_MAP = str.maketrans(
    {
        "á": "a",
        "ä": "a",
        "č": "c",
        "ď": "d",
        "é": "e",
        "ě": "e",
        "í": "i",
        "ň": "n",
        "ó": "o",
        "ö": "o",
        "ř": "r",
        "š": "s",
        "ť": "t",
        "ú": "u",
        "ů": "u",
        "ü": "u",
        "ý": "y",
        "ž": "z",
    }
)


def _fold(text: str) -> str:
    return re.sub(r"\s+", " ", text.casefold().translate(_DIACRITIC_MAP)).strip()


def _mentioned_roster_npcs(folded: str) -> list[tuple[str, str]]:
    """Match whole roster names, deduplicating inflections of the same NPC."""
    return [
        (npc_id, home)
        for npc_id, tokens, home in _NPC_ROSTER
        if any(re.search(r"\b" + re.escape(token) + r"\b", folded) for token in tokens)
    ]


def _dialogue_addressees(folded: str) -> list[tuple[str, str]]:
    """An explicit topic is not a second dialogue target."""
    mentions = _mentioned_roster_npcs(folded)
    if len(mentions) < 2:
        return mentions
    topic = re.search(r"\b(?:about|regarding|concerning|o|na)\b", folded)
    if topic:
        prefix = folded[:topic.start()]
        if _TALK_VERB_RE.search(prefix):
            targets = _mentioned_roster_npcs(prefix)
            if targets:
                return targets
    return mentions


def _npc_present(package: dict[str, Any], npc_id: str) -> bool:
    for npc in package.get("npcs_present") or []:
        if str(npc.get("npc_id") or "").casefold() == npc_id:
            return True
    return False


def _talk_interactions_for_npc(
    interactions: list[dict[str, Any]],
    npc_id: str,
) -> list[dict[str, Any]]:
    token = npc_id.casefold()
    out: list[dict[str, Any]] = []
    for row in interactions:
        blob = " ".join(
            [
                str(row.get("interaction_id") or ""),
                str(row.get("label") or ""),
                str(row.get("suggested_action_text") or ""),
            ]
        ).casefold()
        if token not in blob:
            continue
        category = str(row.get("category") or "").casefold()
        iid = str(row.get("interaction_id") or "").casefold()
        if category in {"talk", "quest"} or "talk" in iid or "speak" in iid or "ask" in iid:
            out.append(row)
    return out


def classify_npc_open_intent(text: str) -> str | None:
    """Return ``talk``, ``ambiguous``, or None when text is not an NPC open-intent."""
    folded = _fold(text)
    if not folded:
        return None
    if _NEGATE_RE.search(folded):
        return "ambiguous"
    npc = _dialogue_addressees(folded)
    if not npc:
        return None
    if _AMBIGUOUS_NPC_RE.search(folded):
        return "ambiguous"
    if _TALK_VERB_RE.search(folded):
        return "ambiguous" if len(npc) > 1 else "talk"
    # A shorthand topic must begin with the addressee, not an unrelated
    # action mentioning an NPC (e.g. "inspect the note about Mara").
    names = "|".join(re.escape(token) for _, tokens, _ in _NPC_ROSTER for token in tokens)
    if re.match(rf"^(?:{names})\b\s*[:,]?\s*(?:about|regarding|concerning|o|na)\b", folded):
        return "ambiguous" if len(npc) > 1 else "talk"
    return None


def npc_open_intent_proposal(
    text: str,
    package: dict[str, Any],
    *,
    language: str = "en",
) -> StructuredActionProposal | None:
    kind = classify_npc_open_intent(text)
    if kind is None:
        return None

    folded = _fold(text)
    mentioned = _dialogue_addressees(folded)
    if not mentioned:
        return None
    cs = language == "cs"
    if len(mentioned) > 1:
        names = ", ".join(npc_id.title() for npc_id, _ in mentioned)
        return StructuredActionProposal(
            interaction_id=None,
            normalized_action=text.strip(),
            needs_clarification=True,
            clarification_question=(
                f"S kým chceš mluvit jako první: {names}?" if cs
                else f"Who do you want to speak to first: {names}?"
            ),
            confidence=0.45,
        )
    npc_id, home = mentioned[0]
    display = npc_id.title()

    if kind == "ambiguous":
        question = (
            f"Co přesně chceš říct {display}, nebo se zeptat?"
            if cs
            else f"What exactly do you want to say to {display}, or ask about?"
        )
        return StructuredActionProposal(
            interaction_id=None,
            normalized_action=text.strip(),
            needs_clarification=True,
            clarification_question=question,
            confidence=0.45,
        )

    if not _npc_present(package, npc_id):
        question = (
            f"{display} tu teď není — najdeš ji v {home}."
            if cs and npc_id == "mara"
            else (
                f"{display} tu teď není — je v {home}."
                if cs
                else f"{display} isn't here — try {home}."
            )
        )
        return StructuredActionProposal(
            interaction_id=None,
            normalized_action=text.strip(),
            needs_clarification=True,
            clarification_question=question,
            confidence=0.7,
        )

    interactions = package.get("interactions") or []
    candidates = _talk_interactions_for_npc(interactions, npc_id)
    # When a scene exposes both an always-available conversation and a
    # topic-specific talk chip, free-form questions should reach the shared
    # NPC resolver with their original wording. Exact chip matches are handled
    # earlier by Lite and keep their specific interaction.
    generic_talks = [
        row for row in candidates
        if str(row.get("interaction_id") or "").casefold().rsplit(".", 1)[-1]
        == f"talk_{npc_id}"
    ]
    preserve_player_question = len(generic_talks) == 1
    if len(generic_talks) == 1:
        candidates = generic_talks
    if not candidates:
        question = (
            f"S {display} teď nemůžeš mluvit — zkus jiný přístup."
            if cs
            else f"You can't talk with {display} right now — try another approach."
        )
        return StructuredActionProposal(
            interaction_id=None,
            normalized_action=text.strip(),
            needs_clarification=True,
            clarification_question=question,
            confidence=0.55,
        )

    if len(candidates) > 1:
        # Multiple NPC threads (Caldus bell/vault/green-hand, Nib variants) —
        # defer to scene aliases / generic binder so topical phrasing stays precise.
        return None

    row = candidates[0]
    return StructuredActionProposal(
        interaction_id=row["interaction_id"],
        # Keep the player's question; the Director will bind it to this
        # validated target before handing it to the existing engine resolver.
        normalized_action=(
            text.strip()
            if preserve_player_question
            else row.get("suggested_action_text") or text.strip()
        ),
        intent_kind="talk",
        confidence=0.88,
        target_refs=(npc_id,),
    )
