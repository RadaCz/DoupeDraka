"""Vault of Echoes open-intent: natural language → existing ScenePackage handlers.

Maps free-text onto free/leave prisoner and echo-shard bell weakness.
Never rolls dice or mutates world state — only proposes interaction IDs.
"""

from __future__ import annotations

import re
from typing import Any

from .models import StructuredActionProposal

VAULT = "The Vault of Echoes"

_FREE = "vault.free_prisoner"
_FREE_FORCE = "vault.free_prisoner_force"
_FREE_TOOLS = "vault.free_prisoner_tools"
_FREE_MAGE_HAND = "vault.free_prisoner_mage_hand"
_FREE_GUIDANCE = "vault.free_prisoner_force_guidance"
_ABANDON = "vault.abandon_prisoner"
_ECHO = "vault.echo_shard_weakness"

# CS players say zajatec/písař; EN often "cut chains" / "chained scribe".
_CAPTIVE = (
    r"(?:prisoner|captive|v[eě]z(?:e[nň]|n\w*)|zajate?c\w*|scribe|písa[rř]\w*|pisar\w*)"
)
_FREE_FORCE_RE = re.compile(
    r"(?:force|yank|wrench|athletics|vynut|vyrv|vytrh).{0,40}"
    rf"(?:chain|řetěz|retez|okov|{_CAPTIVE})|"
    r"(?:break|rozbij|cut|přeříz|preriz|přesek|presek).{0,24}(?:chain|řetěz|retez)|"
    r"force the prisoner'?s? chains",
    re.I,
)
_FREE_RE = re.compile(
    # \bpust avoids matching inside Czech opustím (abandon). Quiet mercy — not force/break.
    rf"(?:free|release|rescue|pick|unlock|odemk|osvobo[dď]|\bpust(?:ím|im|it)?|open|otevř|otevr).{{0,40}}"
    rf"(?:{_CAPTIVE}|řetěz|retez|chains)|"
    rf"(?:help|pomoz).{{0,24}}(?:prisoner|captive|v[eě]zn|zajate)",
    re.I,
)

_ABANDON_RE = re.compile(
    rf"(?:leave|abandon|ignore|ignoruj|walk (?:away|on)|nech(?:ám|am)?|"
    rf"odejdi|jdi dál|jdi dal|move on|opust(?:ím|im|it)?).{{0,40}}"
    rf"(?:{_CAPTIVE}|them|him|her|v[eě]zn|je)|"
    r"(?:leave them|nech(?:ám|am)? (?:ho|ji|je)|ignore the captive)|"
    rf"(?:nech(?:ám|am)?).{{0,32}}(?:řetěz|retez|chain)",
    re.I,
)

# CS UI labels the item "střep ozvěny" / "střípek" — match those, not only English "shard".
_ECHO_RE = re.compile(
    r"(?:use|hold|press|spend|přilož|priloz|přiložím|prilozim|použij|pouzij|použít|pouzit|"
    r"vlo[zž]|vložím|vlozim).{0,40}"
    r"(?:echo\s+)?(?:shard|střep|strep|střípek|stripek|střípkem|stripkem|útržek|utrzek).{0,40}"
    r"(?:bell|zvon)|"
    r"(?:echo\s+shard|střep\s+ozvěny|strep\s+ozveny|útržek\s+echa|utrzek\s+echa|"
    r"echo\s+střep|echo\s+strep|střípek\s+ozvěny|stripek\s+ozveny).{0,40}"
    r"(?:bell|zvon|weak|slab|warden|stráž|straz)|"
    r"(?:shard|střep|strep|stříp|strip|útrž|utrz).{0,24}"
    r"(?:on|na|proti|ke|k|do|to|against|with|s ).{0,24}(?:bell|zvon)|"
    # Natural "weaken … with the echo shard" / "oslabím … střípkem ozvěny" (object before item).
    r"(?:weaken|oslab).{0,48}"
    r"(?:echo\s+shard|střep\s+ozvěny|strep\s+ozveny|útržek\s+echa|utrzek\s+echa|"
    r"střípek\s+ozvěny|stripek\s+ozveny|střípkem(?:\s+ozvěny)?|stripkem(?:\s+ozveny)?|"
    r"(?:echo\s+)?(?:shard|střep|strep|střípek|stripek))",
    re.I,
)

_AMBIGUOUS_RE = re.compile(
    r"(?:něco (?:s |se )?(?:v[eě]zn|zvon|trezor|vault)|"
    r"zkusím (?:tu |tady )?(?:něco|neco)|"
    r"what should i do.{0,24}(?:vault|prisoner|bell)|"
    r"co (?:mám|mam) (?:udělat|udelat).{0,24}(?:trezor|v[eě]zn|zvon))",
    re.I,
)

_NEGATE_RE = re.compile(
    r"(?:nechci|nebudu|don't|dont|do not|never|not).{0,40}"
    r"(?:free|osvobo|leave|nech|use|použij|touch|sahat)",
    re.I,
)

# Whole utterance is only a departure verb — not "leave them" / "ignore the captive".
_BARE_DEPARTURE_RE = re.compile(
    r"^(?:(?:i|i'll|i will|we|please|chci)\s+)?"
    r"(?:(?:just|jen|prostě|proste)\s+)?"
    r"(?:leave|walk(?:\s+(?:away|on|off))?|ignore|abandon|move on|"
    r"odejdi|odejít|odejit|jdi dál|jdi dal|nechám|necham|nech)"
    r"(?:\s+(?:now|here|teď|ted|tady))?$",
    re.I,
)


def _fold(text: str) -> str:
    return re.sub(r"\s+", " ", text.casefold()).strip()


def classify_vault_approach(text: str) -> str | None:
    """Return free|free_force|abandon|echo_shard|confirm_depart|ambiguous|None."""
    folded = _fold(text)
    if not folded:
        return None
    if _NEGATE_RE.search(folded):
        return "ambiguous"

    hits: list[str] = []
    # Force/break before quiet free so "cut the chains" is the noisy Athletics path.
    if _FREE_FORCE_RE.search(folded):
        hits.append("free_force")
    elif _FREE_RE.search(folded):
        hits.append("free")
    if _ABANDON_RE.search(folded):
        hits.append("abandon")
    if _ECHO_RE.search(folded):
        hits.append("echo_shard")

    if len(hits) > 1:
        return "ambiguous"
    if len(hits) == 1:
        approach = hits[0]
        if approach in ("free", "free_force"):
            methods = []
            if re.search(r"mage hand|spectral hand|(?:magick|kouzeln)\w*\s+r[uů][ck]\w*", folded):
                methods.append("free_mage_hand")
            if re.search(r"thieves['’]? tools|lockpick|zlod[eě]jsk\w*\s+n[aá]stroj\w*|pakl[ií][cč]", folded):
                methods.append("free_tools")
            if re.search(r"\bguidance\b|\bveden[ií]\b", folded):
                methods.append("free_guidance")
            if len(methods) > 1:
                return "ambiguous"
            if methods:
                if methods[0] == "free_guidance" and approach != "free_force":
                    return "ambiguous"
                if methods[0] != "free_guidance" and approach == "free_force":
                    return "ambiguous"
                return methods[0]
        return approach
    bare = re.sub(r"[.!?…]+$", "", folded).strip()
    if _BARE_DEPARTURE_RE.match(bare):
        return "confirm_depart"
    if _AMBIGUOUS_RE.search(folded):
        return "ambiguous"
    return None


def vault_open_intent_proposal(
    text: str,
    package: dict[str, Any],
    *,
    language: str = "en",
) -> StructuredActionProposal | None:
    if package.get("location_id") != VAULT:
        return None

    approach = classify_vault_approach(text)
    if approach is None:
        return None

    cs = language == "cs"
    interactions = {row["interaction_id"]: row for row in (package.get("interactions") or [])}
    id_by_approach = {
        "free": _FREE,
        "free_force": _FREE_FORCE,
        "free_tools": _FREE_TOOLS,
        "free_mage_hand": _FREE_MAGE_HAND,
        "free_guidance": _FREE_GUIDANCE,
        "abandon": _ABANDON,
        "echo_shard": _ECHO,
    }

    if approach == "ambiguous":
        options: list[str] = []
        if _FREE in interactions:
            options.append("osvobodit vězně" if cs else "free the prisoner")
        if _FREE_FORCE in interactions:
            options.append("vynutit řetězy" if cs else "force the prisoner's chains")
        for iid, en, cz in ((_FREE_TOOLS, "pick the chains with thieves’ tools", "použít zlodějské nástroje"), (_FREE_MAGE_HAND, "free the prisoner with Mage Hand", "použít magickou ruku"), (_FREE_GUIDANCE, "force the chains with Guidance", "použít sílu s Guidance")):
            if iid in interactions:
                options.append(cz if cs else en)
        if _ABANDON in interactions:
            options.append("nechat vězně" if cs else "leave the prisoner")
        if _ECHO in interactions:
            options.append("použít útržek echa na zvony" if cs else "use the echo shard on the bells")
        if not options:
            return StructuredActionProposal(
                interaction_id=None,
                normalized_action=text.strip(),
                narrative_only=True,
                confidence=0.3,
            )
        question = (
            "Co přesně chceš v trezoru zkusit: " + ", nebo ".join(options) + "?"
            if cs
            else "What exactly do you want to try in the vault: " + ", or ".join(options) + "?"
        )
        return StructuredActionProposal(
            interaction_id=None,
            normalized_action=text.strip(),
            needs_clarification=True,
            clarification_question=question,
            confidence=0.45,
        )

    if approach == "confirm_depart":
        # Captive chips are absent until the vault hazard engages the chained figure.
        if _ABANDON not in interactions:
            return None
        question = (
            "Spoutaná postava je pořád tady. Máš na mysli nechat vězně, "
            "nebo jen odejít, aniž bys o nich rozhodl?"
            if cs
            else (
                "The chained captive is still here. Do you mean leave them, "
                "or move on without deciding their fate?"
            )
        )
        return StructuredActionProposal(
            interaction_id=None,
            normalized_action=text.strip(),
            needs_clarification=True,
            clarification_question=question,
            confidence=0.55,
        )

    interaction_id = id_by_approach[approach]
    row = interactions.get(interaction_id)
    if not row:
        labels = {
            "free": (
                "Osvobození vězně tu teď není nabízené — nejdřív prozkoumej trezor (padající kameny)."
                if cs
                else "Freeing the prisoner is not available yet — explore the vault first (falling stones)."
            ),
            "free_force": ("Řetězy teď nelze vynutit." if cs else "Forcing the chains is not available right now."),
            "free_tools": ("Zlodějské nástroje teď nelze použít." if cs else "Picking the chains with thieves’ tools is not available right now."),
            "free_mage_hand": ("Magickou ruku teď nelze použít." if cs else "Mage Hand is not available for these chains right now."),
            "free_guidance": ("Guidance teď nelze použít k vynucení řetězů." if cs else "Guidance is not available for forcing these chains right now."),
            "abandon": (
                "Opuštění vězně tu teď není nabízené — nejdřív prozkoumej trezor."
                if cs
                else "Leaving the prisoner is not available yet — explore the vault first."
            ),
            "echo_shard": (
                "Použití útržku echa tu teď není k dispozici — potřebuješ shard a nevyužitou slabinu."
                if cs
                else "Using the echo shard is not available — you need the shard and an unused bell weakness."
            ),
        }
        return StructuredActionProposal(
            interaction_id=None,
            normalized_action=text.strip(),
            needs_clarification=True,
            clarification_question=labels[approach],
            confidence=0.5,
        )

    intent_kind = "use_item" if approach == "echo_shard" else ("cast" if approach in ("free_mage_hand", "free_guidance") else "manipulate")
    return StructuredActionProposal(
        interaction_id=interaction_id,
        normalized_action=row.get("suggested_action_text") or text.strip(),
        intent_kind=intent_kind,
        confidence=0.88,
        target_refs=(),
    )
