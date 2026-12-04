"""Deterministic Lite responses for free-form narrative turns."""

from __future__ import annotations

from typing import Any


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
    if language == "cs":
        base = f"Zkoušíš: {action.strip()}."
        if scene_note:
            return f"{base} V {location} si všímáš kontextu scény — {scene_note} Nic se v pravidlech hry nemění, dokud neprovedeš konkrétní akci, kterou engine zná."
        return (
            f"{base} V {location} se nic mechanicky nevyřešilo — popis je jen roleplay, "
            "dokud nezadáš cestování, boj, quest chip nebo jinou podporovanou akci."
        )
    base = f"You try: {action.strip()}."
    if scene_note:
        return (
            f"{base} At {location}, you take in what is already here — {scene_note} "
            "No dice, loot, or quest flags change until the rules engine resolves a supported action."
        )
    return (
        f"{base} At {location}, nothing mechanical resolves yet — this is roleplay only "
        "until you use travel, combat, a quest step, or another supported command."
    )