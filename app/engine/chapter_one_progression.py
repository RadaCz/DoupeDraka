"""Story-paced XP and first vault descent (Chapter 1, Sprint 15)."""

from __future__ import annotations

from typing import Callable

from .srd_chapter_one_facts import BANDIT_SHRINE_EVIDENCE_FLAG
from .combat_positioning import ensure_encounter_distance
from .encounters import build_monster
from .models import CharacterState, MonsterState
from .engine_constants import XP_PER_LEVEL
from .ruleset_v1 import MAX_MVP_LEVEL

LevelUpFn = Callable[[CharacterState], tuple[list[str], dict]]

VAULT_ROUTE_REVEAL_XP = 50
VAULT_FIRST_DESCENT_STORY_XP = 85
# Enough that bell return + vault route + evidence + descent reaches L3 without survey grind.
BANDIT_EVIDENCE_STORY_XP = 50
FIRST_DESCENT_MONSTER_KEY = "kobold"
VAULT_LOCATION = "The Vault of Echoes"

FLAG_VAULT_ROUTE_XP = "story_xp_vault_route_awarded"
FLAG_VAULT_DESCENT_SPAWNED = "vault_first_descent_spawned"
FLAG_VAULT_DESCENT_STORY_XP = "vault_first_descent_story_awarded"
FLAG_BANDIT_EVIDENCE_XP = "story_xp_bandit_evidence_awarded"


def apply_xp_with_level_ups(
    character: CharacterState,
    amount: int,
    level_up: LevelUpFn,
    *,
    reason_line: str | None = None,
) -> tuple[list[str], dict]:
    """Add XP (amount may be 0 to only flush pending level-ups) until below threshold or max."""
    events: list[str] = []
    facts: dict = {}
    if character.level >= MAX_MVP_LEVEL:
        character.xp = min(character.xp, XP_PER_LEVEL - 1)
        return events, facts
    if amount > 0:
        character.xp += amount
        if reason_line:
            events.append(reason_line)
    elif amount < 0:
        return events, facts
    while (
        character.level < MAX_MVP_LEVEL
        and character.xp >= XP_PER_LEVEL
        and not character.pending_ability_score_improvement
    ):
        level_events, level_facts = level_up(character)
        if not level_events and not level_facts:
            break
        events.extend(level_events)
        if level_facts:
            facts = level_facts
    return events, facts


def grant_idempotent_story_xp(
    character: CharacterState,
    amount: int,
    flag_key: str,
    level_up: LevelUpFn,
    reason_line: str,
) -> tuple[list[str], dict, bool]:
    """Award story XP once. Flag is set only after XP is applied so thresholds stack."""
    if character.quest_flags.get(flag_key):
        return [], {}, False
    events, facts = apply_xp_with_level_ups(
        character,
        amount,
        level_up,
        reason_line=reason_line,
    )
    character.quest_flags[flag_key] = True
    return events, facts, True


def award_vault_route_reveal_xp(
    character: CharacterState,
    level_up: LevelUpFn,
) -> tuple[list[str], dict, bool]:
    return grant_idempotent_story_xp(
        character,
        VAULT_ROUTE_REVEAL_XP,
        FLAG_VAULT_ROUTE_XP,
        level_up,
        f"You gain {VAULT_ROUTE_REVEAL_XP} XP for uncovering the vault route.",
    )


def award_vault_first_descent_story_xp(
    character: CharacterState,
    level_up: LevelUpFn,
) -> tuple[list[str], dict, bool]:
    if not character.quest_flags.get(FLAG_VAULT_DESCENT_SPAWNED) or not character.quest_flags.get("_vault_descent_cleared_kill"):
        return [], {}, False
    return grant_idempotent_story_xp(
        character,
        VAULT_FIRST_DESCENT_STORY_XP,
        FLAG_VAULT_DESCENT_STORY_XP,
        level_up,
        f"You gain {VAULT_FIRST_DESCENT_STORY_XP} XP for surviving the vault's first descent.",
    )


def award_bandit_evidence_story_xp(
    character: CharacterState,
    level_up: LevelUpFn,
) -> tuple[list[str], dict, bool]:
    """One-time XP for securing the shrine ledger — stealth, talk, or captain fight."""
    if not character.quest_flags.get(BANDIT_SHRINE_EVIDENCE_FLAG):
        return [], {}, False
    return grant_idempotent_story_xp(
        character,
        BANDIT_EVIDENCE_STORY_XP,
        FLAG_BANDIT_EVIDENCE_XP,
        level_up,
        f"You gain {BANDIT_EVIDENCE_STORY_XP} XP for securing proof of the stolen shrine goods.",
    )


def begin_vault_first_descent(
    character: CharacterState,
    *,
    difficulty: str,
) -> tuple[list[str], MonsterState | None]:
    """One-time scripted encounter on first entry to the Vault (or reprise if fled)."""
    if character.location != VAULT_LOCATION:
        return [], None
    if not character.quest_flags.get("vault_unlocked"):
        return [], None
    if character.quest_flags.get(FLAG_VAULT_DESCENT_STORY_XP):
        return [], None
    if character.in_combat:
        return [], None

    reprise = character.quest_flags.get(FLAG_VAULT_DESCENT_SPAWNED)
    if reprise and character.quest_flags.get("_vault_descent_cleared_kill"):
        return [], None

    if not reprise:
        character.quest_flags[FLAG_VAULT_DESCENT_SPAWNED] = True

    monster = build_monster(difficulty, FIRST_DESCENT_MONSTER_KEY)
    from .combat_continuity import clear_post_combat_continuity

    clear_post_combat_continuity(character)
    character.in_combat = True
    character.combat_turn = "player"
    character.combat_round = 0
    character.exploration_cooldown = 1
    from .class_features import mark_player_turn_start

    mark_player_turn_start(character)
    distance_lines = ensure_encounter_distance(character, FIRST_DESCENT_MONSTER_KEY)

    lead = (
        "The echoes still hunt anyone who fled the threshold."
        if reprise
        else "New discovery: The vault's first descent tests every pilgrim."
    )
    from .equipment import vault_descent_names_worn_craft

    events = [
        lead,
        "A kobold scout darts from the bell-chains — the vault still defends itself.",
        f"An enemy appears: {monster.name} ({monster.hp} HP).",
        "The creature has not attacked yet. Choose your next action.",
        *distance_lines,
    ]
    notice = vault_descent_names_worn_craft(character)
    if notice:
        events.append(notice)
    return events, monster


def on_vault_descent_victory(character: CharacterState, defeated_key: str) -> None:
    """Only the scripted descent enemy can clear the descent."""
    if (
        character.location == VAULT_LOCATION
        and defeated_key == FIRST_DESCENT_MONSTER_KEY
        and character.quest_flags.get(FLAG_VAULT_DESCENT_SPAWNED)
    ):
        character.quest_flags["_vault_descent_cleared_kill"] = True
