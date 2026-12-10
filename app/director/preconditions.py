"""Pure precondition checks for ScenePackage interactions."""

from __future__ import annotations

from typing import Any

from app.engine.models import CharacterState


def preconditions_met(character: CharacterState, preconditions: dict[str, Any]) -> bool:
    flags = character.quest_flags
    if preconditions.get("not_in_combat") and character.in_combat:
        return False
    for key in preconditions.get("quest_flags_required") or ():
        if not flags.get(key):
            return False
    for key in preconditions.get("quest_flags_absent") or ():
        if flags.get(key):
            return False
    any_flags = preconditions.get("quest_flags_any") or ()
    if any_flags and not any(flags.get(key) for key in any_flags):
        return False
    for item in preconditions.get("inventory_any") or ():
        if not any(item.casefold() in inv.casefold() for inv in character.inventory):
            return False
    for item in preconditions.get("inventory_absent") or ():
        if any(item.casefold() in inv.casefold() for inv in character.inventory):
            return False
    min_level = preconditions.get("min_level")
    if min_level is not None and character.level < int(min_level):
        return False
    max_level = preconditions.get("max_level")
    if max_level is not None and character.level > int(max_level):
        return False
    locations = preconditions.get("location_in") or ()
    if locations and character.location not in locations:
        return False
    moral_key = preconditions.get("moral_choice_pending")
    if moral_key is not None and flags.get(moral_key):
        return False
    return True


def filter_interactions(
    character: CharacterState,
    interactions: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    return [
        row
        for row in interactions
        if preconditions_met(character, row.get("preconditions") or {})
    ]