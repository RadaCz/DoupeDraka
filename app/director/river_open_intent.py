"""Underground River open-intent: natural language → existing ScenePackage handlers.

Maps free-text onto ferry-chain inspect / secure / balance, optional echo shard,
and crypt-side travel after a successful crossing.
Never rolls dice or mutates world state — only proposes interaction IDs.
"""

from __future__ import annotations

import re
from typing import Any

from .models import StructuredActionProposal

RIVER = "The Underground River"

_INSPECT = "river.inspect_chain"
_SECURE = "river.secure_chain"
_SECURE_GUIDANCE = "river.secure_chain_guidance"
_BALANCE = "river.balance_chain"
_ECHO = "river.use_echo_shard"
_TRAVEL = "river.travel_crypt"

_INSPECT_RE = re.compile(
    r"(?:inspect|examine|study|prohléd|prohled|prozkoum|zkoum).{0,40}"
    r"(?:chain|řetěz|retez|ferry|přívoz|privoz|lan)|"
    r"(?:broken|zlomen|přetržen|pretrzen).{0,24}"
    r"(?:chain|řetěz|retez|ferry)|"
    r"(?:look|kouk).{0,24}(?:at|na|over).{0,24}"
    r"(?:chain|řetěz|retez|ferry|přívoz|privoz)",
    re.I,
)

_SECURE_RE = re.compile(
    r"(?:secure|lash|tie|knot|fix|zajisti|zajistím|zajistim|"
    r"přivaž|privaz|uváž|uvaz|uvážu|uvazu).{0,40}"
    r"(?:chain|řetěz|retez|ferry|přívoz|privoz)|"
    r"(?:chain|řetěz|retez).{0,32}"
    r"(?:secure|lash|tie|zajisti|přivaž|privaz)",
    re.I,
)

_BALANCE_RE = re.compile(
    r"(?:balance|carefully|acrobatic|přeléz|prelez|přeběž|prebez|"
    r"přejd|prejd|cross|opatrn|vyvaž|vyvaz).{0,40}"
    r"(?:chain|řetěz|retez|ferry|přívoz|privoz|crossing|přechod|prechod|"
    r"stone|stones|kamen|kluzk|slick|wet)|"
    r"(?:walk|creep|slip|přejd|prejd).{0,24}(?:along|across|po).{0,24}"
    r"(?:chain|ferry|stone|stones|kamen|kluzk|slick|wet)|"
    r"(?:carefully balance|balance along|balance across)",
    re.I,
)

# CS UI labels the item "střep ozvěny" — match that, not only English "shard".
_ECHO_RE = re.compile(
    r"(?:use|hold|press|part|přilož|priloz|použij|pouzij|použít|pouzit|rozestup).{0,40}"
    r"(?:echo\s+)?(?:shard|střep|strep).{0,40}(?:water|vod|řek|rek|ferry|crossing)|"
    r"(?:echo\s+shard|střep\s+ozvěny|strep\s+ozveny|útržek\s+echa|utrzek\s+echa|"
    r"echo\s+střep|echo\s+strep).{0,40}"
    r"(?:water|vod|part|rozestup|crossing)|"
    r"(?:shard|střep|strep|útrž|utrz).{0,24}(?:on|na|proti|to|k).{0,24}"
    r"(?:water|vod|řek|rek)",
    re.I,
)

_TRAVEL_RE = re.compile(
    r"(?:travel|cross|continue|jdi|půjdu|pujdu|přejd|prejd).{0,40}"
    r"(?:crypt|krypt|forgotten)|"
    r"(?:take|use).{0,24}(?:river|crossing|přechod|prechod).{0,40}"
    r"(?:crypt|krypt)|"
    r"(?:toward|towards|ke|k).{0,24}(?:forgotten )?crypt|"
    r"travel to The Forgotten Crypt",
    re.I,
)

_AMBIGUOUS_RE = re.compile(
    r"(?:něco (?:s |se )?(?:řetěz|retez|řek|rek|přívoz|privoz|ferry)|"
    r"zkusím (?:tu |tady )?(?:něco|neco)|"
    r"what should i do.{0,24}(?:river|chain|ferry|crossing)|"
    r"co (?:mám|mam) (?:udělat|udelat).{0,24}(?:řek|rek|řetěz|retez|přívoz))",
    re.I,
)

_NEGATE_RE = re.compile(
    r"(?:nechci|nebudu|don't|dont|do not|never|not).{0,40}"
    r"(?:inspect|prohléd|secure|zajisti|balance|cross|use|použij|touch|sahat)",
    re.I,
)


def _fold(text: str) -> str:
    return re.sub(r"\s+", " ", text.casefold()).strip()


def classify_river_approach(text: str) -> str | None:
    """Return inspect|secure|balance|echo_shard|travel_crypt|ambiguous|None."""
    folded = _fold(text)
    if not folded:
        return None
    if _NEGATE_RE.search(folded):
        return "ambiguous"

    hits: list[str] = []
    if _INSPECT_RE.search(folded):
        hits.append("inspect")
    if _SECURE_RE.search(folded):
        hits.append("secure")
    if _BALANCE_RE.search(folded):
        hits.append("balance")
    if _ECHO_RE.search(folded):
        hits.append("echo_shard")
    if _TRAVEL_RE.search(folded):
        hits.append("travel_crypt")

    # Prefer the skill/crossing verbs when "chain" also matches inspect.
    if "secure" in hits and "inspect" in hits:
        hits = [h for h in hits if h != "inspect"]
    if "balance" in hits and "inspect" in hits:
        hits = [h for h in hits if h != "inspect"]
    if "echo_shard" in hits and "inspect" in hits:
        hits = [h for h in hits if h != "inspect"]

    if len(hits) > 1:
        return "ambiguous"
    if len(hits) == 1:
        return hits[0]
    if _AMBIGUOUS_RE.search(folded):
        return "ambiguous"
    return None


def river_open_intent_proposal(
    text: str,
    package: dict[str, Any],
    *,
    language: str = "en",
) -> StructuredActionProposal | None:
    if package.get("location_id") != RIVER:
        return None

    approach = classify_river_approach(text)
    if approach is None:
        return None

    cs = language == "cs"
    interactions = {row["interaction_id"]: row for row in (package.get("interactions") or [])}
    id_by_approach = {
        "inspect": _INSPECT,
        "secure": _SECURE,
        "balance": _BALANCE,
        "echo_shard": _ECHO,
        "travel_crypt": _TRAVEL,
    }

    if approach == "ambiguous":
        options: list[str] = []
        if _INSPECT in interactions:
            options.append("prohlédnout zlomený řetěz" if cs else "inspect the broken ferry chain")
        if _SECURE in interactions:
            options.append("zajistit řetěz" if cs else "secure the ferry chain")
        if _BALANCE in interactions:
            options.append("opatrně přejít po řetězu" if cs else "carefully balance along the chain")
        if _ECHO in interactions:
            options.append("použít útržek echa na vodu" if cs else "use the echo shard to part the water")
        if _TRAVEL in interactions:
            options.append("jít do Zapomenuté krypty" if cs else "travel to the Forgotten Crypt")
        if not options:
            return StructuredActionProposal(
                interaction_id=None,
                normalized_action=text.strip(),
                narrative_only=True,
                confidence=0.3,
            )
        question = (
            "Co přesně chceš u řeky zkusit: " + ", nebo ".join(options) + "?"
            if cs
            else "What exactly do you want to try at the river: " + ", or ".join(options) + "?"
        )
        return StructuredActionProposal(
            interaction_id=None,
            normalized_action=text.strip(),
            needs_clarification=True,
            clarification_question=question,
            confidence=0.45,
        )

    interaction_id = id_by_approach[approach]
    if approach in ("secure", "balance") and re.search(r"\bguidance\b|\bveden[ií]\b", _fold(text)):
        interaction_id += "_guidance"
        if interaction_id not in interactions:
            if approach == "secure" and _BALANCE in interactions and _SECURE not in interactions:
                shard = " nebo použij útržek echa" if cs and _ECHO in interactions else (
                    " or use an Echo shard" if _ECHO in interactions else ""
                )
                question = (
                    f"Vedení už řetěz nezajistí; Atletika je vyčerpaná. Přejdi přes řetěz s rizikem zranění{shard}."
                    if cs
                    else f"Guidance cannot secure the chain now; Athletics is spent. Balance across at 1d6 risk{shard}."
                )
            else:
                question = (
                    "Guidance teď při přechodu není dostupné."
                    if cs
                    else "Guidance is not available for this crossing right now."
                )
            return StructuredActionProposal(
                interaction_id=None,
                normalized_action=text.strip(),
                needs_clarification=True,
                clarification_question=question,
                confidence=0.5,
            )
    row = interactions.get(interaction_id)
    if not row:
        if approach == "secure" and _BALANCE in interactions and _SECURE not in interactions:
            shard = " nebo použij útržek echa" if cs and _ECHO in interactions else (
                " or use an Echo shard" if _ECHO in interactions else ""
            )
            if _SECURE_GUIDANCE in interactions:
                secure_not_available = (
                    f"První uzel povolil. Zkus jednou Vedení, nebo přejdi přes řetěz s rizikem zranění{shard}."
                    if cs
                    else f"The first knot slipped. Try once with Guidance or balance across at 1d6 risk{shard}."
                )
            else:
                secure_not_available = (
                    f"Atletika už další pokus nemá. Přejdi přes řetěz s rizikem zranění{shard}."
                    if cs
                    else f"The Athletics approach is spent. Balance across at 1d6 risk{shard}."
                )
            return StructuredActionProposal(
                interaction_id=None,
                normalized_action=text.strip(),
                needs_clarification=True,
                clarification_question=secure_not_available,
                confidence=0.5,
            )
        labels = {
            "inspect": (
                "Řetěz už jsi prohlédl — teď ho zajisti, přejdi, nebo použij útržek echa."
                if cs
                else "You've already inspected the chain — secure it, balance across, or use the echo shard."
            ),
            "secure": (
                "Zajištění řetězu tu teď není nabízené — nejdřív prohlédni přívoz."
                if cs
                else "Securing the chain is not available — inspect the ferry first."
            ),
            "balance": (
                "Přechod po řetězu tu teď není nabízený — nejdřív prohlédni přívoz."
                if cs
                else "Balancing along the chain is not available — inspect the ferry first."
            ),
            "echo_shard": (
                "Útržek echa tu teď nelze použít — potřebuješ shard a prohlédnutý přívoz."
                if cs
                else "The echo shard cannot part the water here yet — you need the shard and an inspected ferry."
            ),
            "travel_crypt": (
                "Cesta do krypty tu teď není otevřená — nejdřív vyřeš přechod."
                if cs
                else "The crypt crossing is not open yet — finish a river approach first."
            ),
        }
        return StructuredActionProposal(
            interaction_id=None,
            normalized_action=text.strip(),
            needs_clarification=True,
            clarification_question=labels[approach],
            confidence=0.5,
        )

    intent_kind = {
        "inspect": "inspect",
        "secure": "skill",
        "balance": "skill",
        "echo_shard": "use_item",
        "travel_crypt": "travel",
    }[approach]
    return StructuredActionProposal(
        interaction_id=interaction_id,
        normalized_action=row.get("suggested_action_text") or text.strip(),
        intent_kind=intent_kind,
        confidence=0.88,
        target_refs=(),
    )
