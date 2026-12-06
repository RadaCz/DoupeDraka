"""Post-combat ↔ exploration continuity helpers.

Reuses CharacterState.exploration_cooldown + a single ephemeral quest flag.
No parallel memory store — ScenePackage reads the same engine fields.
"""

from __future__ import annotations

from .models import CharacterState

FLAG_POST_COMBAT_FLED = "_post_combat_fled"

# Player-facing copy: never imply healing ("catch your breath" / "recover").
POST_COMBAT_FLED_FACT = (
    "You broke away from the fight — surveying again so soon will not find a new threat."
)
POST_COMBAT_WON_FACT = (
    "The fight just ended — surveying again so soon will not find a new threat."
)
POST_COMBAT_RISK_SUMMARY = (
    "Surveying again so soon will not check for a new threat."
)


def mark_combat_exit_fled(character: CharacterState) -> None:
    character.quest_flags[FLAG_POST_COMBAT_FLED] = True


def mark_combat_exit_won(character: CharacterState) -> None:
    character.quest_flags.pop(FLAG_POST_COMBAT_FLED, None)


def clear_post_combat_continuity(character: CharacterState) -> None:
    character.quest_flags.pop(FLAG_POST_COMBAT_FLED, None)


def tick_exploration_cooldown(character: CharacterState) -> bool:
    """Decrement explore cooldown; clear fled echo when the pause ends."""
    if not character.exploration_cooldown:
        return False
    character.exploration_cooldown -= 1
    if character.exploration_cooldown <= 0:
        clear_post_combat_continuity(character)
    return True


def post_combat_description_fact(character: CharacterState) -> str | None:
    if character.in_combat or not character.exploration_cooldown:
        return None
    if character.quest_flags.get(FLAG_POST_COMBAT_FLED):
        return POST_COMBAT_FLED_FACT
    return POST_COMBAT_WON_FACT


def post_combat_risk(character: CharacterState) -> dict[str, str] | None:
    if character.in_combat or not character.exploration_cooldown:
        return None
    return {
        "risk_id": "post_combat_breath",
        "summary": POST_COMBAT_RISK_SUMMARY,
    }
