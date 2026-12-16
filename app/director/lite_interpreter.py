"""Scene-aware deterministic interpreter (Lite DM)."""

from __future__ import annotations

import re
from typing import Any

from app.engine.intent import (
    AMBIGUOUS,
    CRAFT,
    EQUIP,
    IMBUE,
    SHOP,
    TALK,
    UNKNOWN,
    USE_ITEM,
    parse_action_intent,
)

from .aliases import match_interaction_ids
from .bandit_open_intent import bandit_open_intent_proposal
from .cellar_open_intent import cellar_open_intent_proposal
from .corridor_open_intent import corridor_open_intent_proposal
from .crypt_open_intent import crypt_open_intent_proposal
from .impossible import is_clearly_impossible
from .market_open_intent import market_open_intent_proposal
from .models import StructuredActionProposal
from .npc_open_intent import npc_open_intent_proposal
from .river_open_intent import river_open_intent_proposal
from .shrine_open_intent import shrine_open_intent_proposal
from .vault_open_intent import vault_open_intent_proposal

_CLARIFY_MULTI_EN = "Which do you mean: {labels}?"
_CLARIFY_MULTI_CS = "Které z toho myslíš: {labels}?"
_CLARIFY_AMBIGUOUS_EN = "Your action mixes conflicting goals — what do you want to do first?"
_CLARIFY_AMBIGUOUS_CS = "Ta akce míchá několik cílů — co chceš udělat jako první?"
_UNSUPPORTED_WORLD_EN = "That request is not possible in this world."
_UNSUPPORTED_WORLD_CS = "Tohle v tomto světě nejde."

# Generic talk phrasing — topic keywords mean the player already named a specific thread.
_GENERIC_TALK_RE = re.compile(
    r"(?:talk|speak|ask|mluv|mluvit|promluv|promluv[ií]m|zept|zeptat|"
    r"chci\s+(?:si\s+)?(?:promluvit|mluvit)|I'd like to talk)",
    re.I,
)
_SPECIFIC_TOPIC_RE = re.compile(
    r"\b(?:about|o|na|regarding|concerning)\b|"
    r"\b(?:bell|zvon|vault|krypt|echo|ledger|doklad|bandit|green\s*hand|green\s*map|"
    r"zelen\w*|značk\w*|znack\w*|fragment|útržek|utrzek|altar|mísa|misa|"
    r"warden|str[aá][zž]ce|strazce|pit|j[aá]m[auy]?|report|ohl[aá]s|"
    r"victory|fell|padl|poraz)\b",
    re.I,
)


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


def _proposal_from_hits(
    text: str,
    interactions: list[dict[str, Any]],
    hits: list[tuple[str, float]],
    *,
    language: str,
) -> StructuredActionProposal | None:
    if not hits:
        return None
    cs = language == "cs"
    if len(hits) > 1:
        by_id = {row["interaction_id"]: row for row in interactions}
        labels = [by_id.get(iid, {}).get("label", iid) for iid, _ in hits[:3]]
        template = _CLARIFY_MULTI_CS if cs else _CLARIFY_MULTI_EN
        return StructuredActionProposal(
            interaction_id=None,
            normalized_action=text.strip(),
            needs_clarification=True,
            clarification_question=template.format(labels=", ".join(labels)),
            confidence=0.4,
        )
    iid, conf = hits[0]
    row = next(r for r in interactions if r["interaction_id"] == iid)
    action = row.get("suggested_action_text") or text.strip()
    return StructuredActionProposal(
        interaction_id=iid,
        normalized_action=action,
        confidence=conf,
    )


def _npc_tokens(package: dict[str, Any]) -> list[tuple[str, str]]:
    """Return (match_token, display_name) for NPCs present in the scene package."""
    tokens: list[tuple[str, str]] = []
    for npc in package.get("npcs_present") or []:
        npc_id = str(npc.get("npc_id") or "").strip()
        name = str(npc.get("name") or npc.get("display_name") or "").strip()
        for raw in (name, npc_id):
            token = raw.casefold().strip()
            if token and (token, name or npc_id) not in tokens:
                tokens.append((token, name or npc_id))
    return tokens


def _mentioned_npc_token(text: str, package: dict[str, Any]) -> str | None:
    folded = text.casefold()
    # Prefer longer tokens (e.g. full name over short id) when multiple match.
    hits = sorted(
        (token for token, _ in _npc_tokens(package) if token and token in folded),
        key=len,
        reverse=True,
    )
    return hits[0] if hits else None


def _is_generic_npc_talk(text: str, intent_kind: str | None) -> bool:
    """True when the player asks to talk without naming a specific quest topic."""
    if _SPECIFIC_TOPIC_RE.search(text):
        return False
    if intent_kind == TALK:
        return True
    return bool(_GENERIC_TALK_RE.search(text))


def _interactions_for_npc(interactions: list[dict[str, Any]], npc_token: str) -> list[dict[str, Any]]:
    token = npc_token.casefold()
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
        # Talk / quest dialogue with the NPC — never travel/survey/inspect clutter.
        if category in {"talk", "quest"} or "talk" in iid or "speak" in iid or "ask" in iid:
            out.append(row)
    return out


def _bind_generic_npc_talk(
    text: str,
    package: dict[str, Any],
    *,
    language: str,
    intent_kind: str | None,
) -> StructuredActionProposal | None:
    """Map plain 'talk to <NPC>' onto the single safe available scene interaction."""
    if not _is_generic_npc_talk(text, intent_kind):
        return None
    npc_token = _mentioned_npc_token(text, package)
    if not npc_token:
        return None
    interactions = package.get("interactions") or []
    candidates = _interactions_for_npc(interactions, npc_token)
    if not candidates:
        return None
    hits = [(row["interaction_id"], 0.8) for row in candidates]
    return _proposal_from_hits(text, interactions, hits, language=language)


def lite_interpret(
    text: str,
    package: dict[str, Any],
    *,
    language: str = "en",
    inventory: list[str] | None = None,
) -> StructuredActionProposal | None:
    interactions = package.get("interactions") or []
    exact = _exact_interaction_match(text, interactions)
    if exact:
        return exact

    # Resolve explicit NPC ambiguity and corridor dialogue before scene keyword rules.
    npc_open = npc_open_intent_proposal(text, package, language=language)
    if npc_open and (npc_open.needs_clarification or package.get("location_id") == "The Sunken Corridor"):
        return npc_open

    # Cellar open-intent before broad aliases so pry ≠ force and listen ≠ survey.
    cellar = cellar_open_intent_proposal(
        text,
        package,
        language=language,
        inventory=inventory,
    )
    if cellar:
        return cellar

    # Bandit Camp open-intent: natural stealth/social → existing skill challenges.
    bandit = bandit_open_intent_proposal(text, package, language=language)
    if bandit:
        return bandit

    # Sunken Corridor open-intent: tracks / water / stalker / waterway travel.
    corridor = corridor_open_intent_proposal(text, package, language=language)
    if corridor:
        return corridor

    intent_early = parse_action_intent(text)
    if intent_early.kind in (SHOP, USE_ITEM, EQUIP, CRAFT, IMBUE) and not intent_early.needs_clarification:
        return StructuredActionProposal(
            interaction_id=None,
            normalized_action=text.strip(),
            intent_kind=intent_early.kind,
            confidence=intent_early.confidence,
        )

    # Goblin Market open-intent: bell ask / stall inspect / ledger bargains.
    market = market_open_intent_proposal(text, package, language=language)
    if market:
        return market

    # Shrine open-intent: Caldus bandit-ledger briefing (telegraphic paraphrases).
    shrine = shrine_open_intent_proposal(text, package, language=language)
    if shrine:
        return shrine

    # Forgotten Crypt open-intent: sarcophagus inspect / echo relic study.
    crypt = crypt_open_intent_proposal(text, package, language=language)
    if crypt:
        return crypt

    # Underground River open-intent: ferry chain / crossing / crypt travel.
    river = river_open_intent_proposal(text, package, language=language)
    if river:
        return river

    # Vault of Echoes open-intent: prisoner mercy / echo shard on bells.
    vault = vault_open_intent_proposal(text, package, language=language)
    if vault:
        return vault

    # NPC open-intent: topical ask/warn + absent-NPC honesty before broad aliases.
    if npc_open:
        return npc_open

    # Scene aliases before generic intent short-circuit — otherwise "talk to Caldus"
    # never reaches contextual matching when speak_caldus is intentionally hidden.
    allowed = [row["interaction_id"] for row in interactions]
    alias_hits = match_interaction_ids(text, allowed)
    alias_proposal = _proposal_from_hits(text, interactions, alias_hits, language=language)
    if alias_proposal:
        return alias_proposal

    intent = parse_action_intent(text)
    npc_talk = _bind_generic_npc_talk(
        text,
        package,
        language=language,
        intent_kind=intent.kind,
    )
    if npc_talk:
        return npc_talk

    if intent.kind not in (UNKNOWN, AMBIGUOUS) and not intent.needs_clarification:
        return StructuredActionProposal(
            interaction_id=None,
            normalized_action=text.strip(),
            intent_kind=intent.kind,
            confidence=intent.confidence,
        )

    if intent.kind == AMBIGUOUS:
        return StructuredActionProposal(
            interaction_id=None,
            normalized_action=text.strip(),
            needs_clarification=True,
            clarification_question=_CLARIFY_AMBIGUOUS_CS if language == "cs" else _CLARIFY_AMBIGUOUS_EN,
            confidence=intent.confidence,
        )
    if is_clearly_impossible(text):
        return StructuredActionProposal(
            interaction_id=None,
            normalized_action=text.strip(),
            unsupported=True,
            unsupported_message=_UNSUPPORTED_WORLD_CS if language == "cs" else _UNSUPPORTED_WORLD_EN,
        )
    return StructuredActionProposal(
        interaction_id=None,
        normalized_action=text.strip(),
        narrative_only=True,
        confidence=0.35,
    )
