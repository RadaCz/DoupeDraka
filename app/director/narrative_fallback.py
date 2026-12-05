"""Deterministic Lite responses for free-form narrative turns."""

from __future__ import annotations

import re
from typing import Any

# Czech diacritics / common Czech intent stems — used only to avoid mixed prefixes.
_CS_ACTION_RE = re.compile(
    r"[áčďéěíňóřšťúůýž]|zkusím|zkus|přilož|priloz|zaposlouch|zatlač|zatlac|"
    r"opřu|opru|nastraž|nastraz|prohléd|prohled|poslouch|vypáč|vypac|"
    r"nechci|najdu|podep",
    re.I,
)
_EN_ACTION_RE = re.compile(
    r"\b(?:i'll|i |try|push|listen|pry|inspect|examine|force|open|with my|the panel)\b",
    re.I,
)


def _action_echo_safe(action: str, *, language: str) -> bool:
    """True when echoing the player line will not mix EN templates with CS text (or reverse)."""
    text = action.strip()
    if not text:
        return False
    has_cs = bool(_CS_ACTION_RE.search(text))
    has_en = bool(_EN_ACTION_RE.search(text))
    if language == "cs":
        return has_cs or not has_en
    return has_en or not has_cs


def narrative_scene_response(
    action: str,
    package: dict[str, Any],
    *,
    language: str = "en",
) -> str:
    """Honest scene-grounded line for journaling; no mechanical claims."""
    location = package.get("location_id") or "here"
    facts = package.get("description_facts") or []
    scene_note = facts[0] if facts else None
    echo = _action_echo_safe(action, language=language)
    if language == "cs":
        base = f"Zkoušíš: {action.strip()}." if echo else "Jednáš podle svého záměru."
        if scene_note:
            return (
                f"{base} V {location} si všímáš kontextu scény — {scene_note} "
                "Nic se v pravidlech hry nemění, dokud neprovedeš konkrétní akci, kterou engine zná."
            )
        return (
            f"{base} V {location} se nic mechanicky nevyřešilo — popis je jen roleplay, "
            "dokud nezadáš cestování, boj, quest chip nebo jinou podporovanou akci."
        )
    base = f"You try: {action.strip()}." if echo else "You act on your intent."
    if scene_note:
        return (
            f"{base} At {location}, you take in what is already here — {scene_note} "
            "No dice, loot, or quest flags change until the rules engine resolves a supported action."
        )
    return (
        f"{base} At {location}, nothing mechanical resolves yet — this is roleplay only "
        "until you use travel, combat, a quest step, or another supported command."
    )
