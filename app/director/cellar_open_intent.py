"""Whispering Cellar open-intent: natural language → ScenePackage-bound proposal.

Maps player phrasing onto existing cellar interactions / engine actions.
Never rolls dice or mutates world state.
"""

from __future__ import annotations

import re
from typing import Any

from .models import StructuredActionProposal

CELLAR = "The Whispering Cellar"
PANEL_OBJECT_ID = "cellar_stone_panel"

_PANEL_RE = re.compile(
    r"(?:panel|desku|deska|desk(?:ou|ou|y)?|kamenn|stone|škrab|skrab|scratch|"
    r"škvír|skvir|crack|slit|passage|průchod|pruchod)",
    re.I,
)
_NEGATE_OPEN_RE = re.compile(
    r"(?:nechci|nebudu|don't|dont|do not|never|not).{0,40}"
    r"(?:otevř|otevr|open|force|vypáč|vypac|pry|push|tlač|tlac)|"
    r"(?:only|jen|pouze).{0,24}(?:podív|podiv|look|inspect|safe|bezpeč|bezpec)",
    re.I,
)
_LISTEN_RE = re.compile(
    r"(?:poslouch|naslouch|přilož|priloz|ucho|"
    r"listen|ear (?:to|against)|hear (?:through|behind))",
    re.I,
)
_INSPECT_RE = re.compile(
    r"(?:prohléd|prohled|prohl[eé]dn|prozkoum|zkoum|inspect|examine|study|"
    r"podív|podiv|look (?:at|over)|scratches|škrab|skrab|"
    r"co (?:je|je to).{0,24}(?:panel|desku|za desk)|"
    r"zjistit.{0,24}(?:za desk|behind)|"
    r"(?:what|what's|whats).{0,24}behind|"
    r"figure out.{0,32}behind|"
    r"behind the (?:panel|stone|desk))",
    re.I,
)
_PRY_RE = re.compile(
    r"(?:vypáč|vypac|páč|pacit|pry|wedge|lever|dýk|dyk|dagger|knife|"
    r"blade|thieves['’]?\s*tools)",
    re.I,
)
_DEX_MECH_RE = re.compile(
    r"(?:mechanism|pojist|pin|jemn|release|uvoln|prsty|opatrn)",
    re.I,
)
_FORCE_RE = re.compile(
    r"(?:zatlač|zatlac|tlač|tlac|vahou|silou|force|push|shoulder|break|"
    r"vynutit|rozraz|ram |otevř|otevr|open)",
    re.I,
)
_SUPPORT_RE = re.compile(
    r"(?:podepř|podepr|podpěr|podper|prop|brace|support|crowbar|páčidl|pacidl|"
    r"najdu|find (?:something|a tool|support)|něčím.{0,24}podep)",
    re.I,
)
_SAFE_LOOK_RE = re.compile(
    r"(?:bezpečn|bezpecn|safe|whether.{0,12}safe|jestli.{0,16}bezpeč)",
    re.I,
)

_PRY_TOOLS = (
    "dagger",
    "dýka",
    "dyka",
    "knife",
    "thieves' tools",
    "thieves’ tools",
    "thieves tools",
    "crowbar",
    "páčidlo",
    "pacidlo",
)


def _fold(text: str) -> str:
    return re.sub(r"\s+", " ", text.casefold()).strip()


def _inventory_labels(package: dict[str, Any], character_inventory: list[str] | None) -> list[str]:
    # Prefer live inventory from caller; package does not carry inventory.
    return [str(item) for item in (character_inventory or [])]


def find_pry_tool(inventory: list[str]) -> str | None:
    for item in inventory:
        folded = item.casefold()
        for tool in _PRY_TOOLS:
            if tool in folded:
                return item
    return None


def classify_cellar_panel_approach(text: str, *, in_cellar: bool = False) -> str | None:
    """Return approach key or None when the utterance is not about the panel.

    When ``in_cellar`` is true, pronoun-only approaches ("pry it", "listen at the crack")
    still bind to the scene panel — the ScenePackage location is already the cellar.
    """
    folded = _fold(text)
    about_panel = bool(_PANEL_RE.search(folded))
    about_crack = any(t in folded for t in ("škvír", "škvíř", "skvir", "skvir", "crack", "slit", "spárau", "spar"))
    actionable = bool(
        _LISTEN_RE.search(folded)
        or _SUPPORT_RE.search(folded)
        or _PRY_RE.search(folded)
        or _FORCE_RE.search(folded)
        or _INSPECT_RE.search(folded)
        or _DEX_MECH_RE.search(folded)
        or _SAFE_LOOK_RE.search(folded)
        or _NEGATE_OPEN_RE.search(folded)
    )
    if not about_panel and not (about_crack and _LISTEN_RE.search(folded)):
        if not (in_cellar and actionable):
            return None

    if _NEGATE_OPEN_RE.search(folded):
        # "I don't want to open it, just check if safe" → inspect, not refuse-only.
        if _SAFE_LOOK_RE.search(folded) or _INSPECT_RE.search(folded) or _LISTEN_RE.search(folded):
            if _LISTEN_RE.search(folded):
                return "listen"
            return "inspect"
        return "refuse_open"
    if _LISTEN_RE.search(folded) and (about_panel or about_crack or "ucho" in folded or "ear" in folded):
        return "listen"
    if _SUPPORT_RE.search(folded):
        return "find_support"
    if _DEX_MECH_RE.search(folded):
        return "pry"  # maps to panel_dex when available (careful work / pry path)
    if _PRY_RE.search(folded) and not any(
        token in folded for token in ("force", "push", "shoulder", "vahou", "zatlač", "zatlac", "vynutit")
    ):
        return "pry"
    if _FORCE_RE.search(folded) and not _INSPECT_RE.search(folded):
        return "force"
    if _INSPECT_RE.search(folded) or _SAFE_LOOK_RE.search(folded):
        return "inspect"
    if about_panel:
        return "ambiguous"
    return None


def cellar_open_intent_proposal(
    text: str,
    package: dict[str, Any],
    *,
    language: str = "en",
    inventory: list[str] | None = None,
) -> StructuredActionProposal | None:
    if package.get("location_id") != CELLAR:
        return None

    approach = classify_cellar_panel_approach(text, in_cellar=True)
    if approach is None:
        return None

    cs = language == "cs"
    interactions = {row["interaction_id"]: row for row in (package.get("interactions") or [])}
    inv = _inventory_labels(package, inventory)
    tool = find_pry_tool(inv)
    target = (PANEL_OBJECT_ID,)

    if approach == "refuse_open":
        question = (
            "Dobře — desku neotevíráš. Chceš ji jen prohlédnout, poslechnout škvíru, nebo něco jiného?"
            if cs
            else "Understood — you are not opening the panel. Do you want to inspect it, listen at the crack, or do something else?"
        )
        return StructuredActionProposal(
            interaction_id=None,
            normalized_action=text.strip(),
            intent_kind="inspect",
            target_refs=target,
            approach="refuse_open",
            confidence=0.95,
            needs_clarification=True,
            clarification_question=question,
        )

    if approach == "ambiguous":
        question = (
            "Jak k desce přistoupíš — prohlédnout, poslechnout, vypáčit, zatlačit, nebo hledat podpěru?"
            if cs
            else "How do you approach the panel — inspect, listen, pry, force it, or look for a brace?"
        )
        return StructuredActionProposal(
            interaction_id=None,
            normalized_action=text.strip(),
            target_refs=target,
            approach="ambiguous",
            confidence=0.45,
            needs_clarification=True,
            clarification_question=question,
        )

    if approach == "inspect":
        row = interactions.get("cellar.inspect_panel")
        # After the panel is known, inspect may not be listed — still use focused inspect text.
        action = (row or {}).get("suggested_action_text") or "inspect the stone panel"
        return StructuredActionProposal(
            interaction_id="cellar.inspect_panel" if row else None,
            normalized_action=action if row else "inspect the stone panel",
            intent_kind="inspect",
            target_refs=target,
            approach="inspect",
            confidence=0.9,
        )

    if approach == "listen":
        # Engine resolves via focused inspect listen path (deterministic info).
        return StructuredActionProposal(
            interaction_id=None,
            normalized_action="listen at the stone panel crack",
            intent_kind="inspect",
            target_refs=target,
            approach="listen",
            confidence=0.9,
        )

    if approach == "find_support":
        return StructuredActionProposal(
            interaction_id=None,
            # Avoid the verb "brace" — engine intent maps it to DEFEND.
            normalized_action="search for a prop for the stone panel",
            intent_kind="explore",
            target_refs=target,
            approach="find_support",
            item_reference=tool,
            confidence=0.88,
        )

    if approach == "pry":
        folded = _fold(text)
        needs_tool = bool(_PRY_RE.search(folded)) and not bool(_DEX_MECH_RE.search(folded))
        if needs_tool and not tool:
            msg = (
                "Nemáš vhodný nástroj na páčení — v inventáři chybí dýka, zlodějské náčiní nebo páčidlo."
                if cs
                else "You have no suitable prying tool — no dagger, thieves' tools, or crowbar in your pack."
            )
            return StructuredActionProposal(
                interaction_id=None,
                normalized_action=text.strip(),
                intent_kind="manipulate",
                target_refs=target,
                approach="pry",
                item_reference=None,
                confidence=0.92,
                unsupported=True,
                unsupported_message=msg,
            )
        # Careful pry / mechanism → existing dexterity panel path when available.
        row = interactions.get("cellar.panel_dex") or interactions.get("cellar.panel_force")
        if row:
            return StructuredActionProposal(
                interaction_id=row["interaction_id"],
                normalized_action=row.get("suggested_action_text") or "work the panel mechanism",
                intent_kind="manipulate",
                target_refs=target,
                approach="pry",
                item_reference=tool,
                ability="Dexterity",
                confidence=0.9,
            )
        return StructuredActionProposal(
            interaction_id=None,
            normalized_action="work the panel mechanism",
            intent_kind="manipulate",
            target_refs=target,
            approach="pry",
            item_reference=tool,
            ability="Dexterity",
            confidence=0.85,
        )

    if approach == "force":
        row = interactions.get("cellar.panel_force")
        if row:
            return StructuredActionProposal(
                interaction_id=row["interaction_id"],
                normalized_action=row.get("suggested_action_text") or "force open the stone panel",
                intent_kind="manipulate",
                target_refs=target,
                approach="force",
                ability="Athletics",
                confidence=0.9,
            )
        # Panel not marked yet — still normalize to force phrasing; engine asks to inspect first.
        return StructuredActionProposal(
            interaction_id=None,
            normalized_action="force open the stone panel",
            intent_kind="manipulate",
            target_refs=target,
            approach="force",
            ability="Athletics",
            confidence=0.85,
        )

    return None
