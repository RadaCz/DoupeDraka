"""Deterministic combat distance and movement (feet) — no grid (Sprint 27)."""

from __future__ import annotations

from dataclasses import dataclass

from .models import CharacterState, MonsterState

DEFAULT_START_DISTANCE_FT = 5
MELEE_REACH_FT = 5

# Encounter-specific opening distance (feet).
ENCOUNTER_START_DISTANCE_FT: dict[str, int] = {
    "kobold": 60,
    "goblin": 5,
    "wolf": 5,
    "skeleton": 5,
    "bandit": 15,
    "hobgoblin": 5,
    "ghoul": 5,
    "orc": 5,
    "bandit_captain": 5,
    "bandit_captain_alerted": 5,
    "ogre": 5,
    "bell_warden": 5,
    "giant_spider": 10,
    "shadow": 5,
    "cultist": 15,
    "animated_armor": 5,
    "dire_wolf": 10,
}


@dataclass(frozen=True)
class MonsterCombatProfile:
    template_key: str
    speed_ft: int
    preferred_melee: bool
    ranged_normal_ft: int = 0
    ranged_long_ft: int = 0
    # Empty dice means the ranged swing uses MonsterState.damage (goblin shortbow matches the scimitar).
    ranged_damage_dice: str = ""
    ranged_damage_bonus: int = 0


# House creatures without pin rows or tuned speeds (not SRD tuples).
_HOUSE_COMBAT_PROFILE_FALLBACK: dict[str, tuple[int, bool]] = {
    "animated_armor": (25, True),
    "bandit_captain_alerted": (30, True),
    "bell_warden": (30, True),
}


def _profile_from_pin(key: str) -> MonsterCombatProfile | None:
    from .srd_monster_traits import resolve_monster_combat_facts_from_pin

    facts = resolve_monster_combat_facts_from_pin(key)
    if facts is None:
        return None
    speed = facts.speed_ft if facts.speed_ft is not None else 30
    preferred_melee = key not in {"kobold"}
    ranged = facts.primary_ranged
    if ranged is None or ranged.long_range_ft <= 0:
        return MonsterCombatProfile(key, speed, preferred_melee)
    melee = facts.primary_melee
    ranged_dice = ""
    ranged_bonus = 0
    if melee is None or ranged.damage_dice != melee.damage_dice or ranged.damage_bonus != melee.damage_bonus:
        ranged_dice = ranged.damage_dice
        ranged_bonus = ranged.damage_bonus
    return MonsterCombatProfile(
        key,
        speed,
        preferred_melee,
        ranged.normal_range_ft,
        ranged.long_range_ft,
        ranged_dice,
        ranged_bonus,
    )


def monster_profile(key: str) -> MonsterCombatProfile:
    pin_profile = _profile_from_pin(key)
    if pin_profile is not None:
        return pin_profile
    if key in _HOUSE_COMBAT_PROFILE_FALLBACK:
        speed, preferred_melee = _HOUSE_COMBAT_PROFILE_FALLBACK[key]
        return MonsterCombatProfile(key, speed, preferred_melee)
    return MonsterCombatProfile(key, 30, True)


def init_combat_distance(character: CharacterState, monster_key: str) -> list[str]:
    distance = ENCOUNTER_START_DISTANCE_FT.get(monster_key, DEFAULT_START_DISTANCE_FT)
    character.combat_distance_ft = max(0, distance)
    character.combat_movement_remaining_ft = max(0, int(character.speed or 30))
    return [f"Combat opens at {character.combat_distance_ft} ft."]


def ensure_encounter_distance(character: CharacterState, monster_key: str) -> list[str]:
    """Set opening distance once per combat — never overwrite an active positioning state."""
    if not character.in_combat:
        return []
    if character.combat_distance_ft > 0:
        return []
    return init_combat_distance(character, monster_key)


def reset_movement_on_player_turn(character: CharacterState) -> None:
    character.combat_movement_remaining_ft = max(0, int(character.speed or 30))


def clear_combat_positioning(character: CharacterState) -> None:
    character.combat_distance_ft = 0
    character.combat_movement_remaining_ft = 0


def movement_remaining(character: CharacterState) -> int:
    return max(0, int(getattr(character, "combat_movement_remaining_ft", 0) or 0))


def apply_player_movement(character: CharacterState, delta_ft: int) -> tuple[bool, list[str]]:
    """Positive delta = retreat; negative = advance toward enemy."""
    if not character.in_combat:
        return False, ["You are not in combat."]
    if delta_ft == 0:
        return False, ["Specify how far to move."]
    remaining = movement_remaining(character)
    steps = abs(delta_ft)
    if steps > remaining:
        return False, [f"You can move at most {remaining} ft this turn (speed {character.speed} ft)."]
    distance = max(0, int(character.combat_distance_ft or 0))
    if delta_ft < 0:
        distance = max(0, distance + delta_ft)
        verb = "advance"
    else:
        distance = distance + delta_ft
        verb = "retreat"
    character.combat_distance_ft = distance
    character.combat_movement_remaining_ft = remaining - steps
    return True, [
        f"You {verb} {steps} ft — now {distance} ft from {character.combatant.get('name', 'the enemy') if character.combatant else 'the enemy'}. "
        f"Movement remaining: {character.combat_movement_remaining_ft} ft."
    ]


def enemy_movement_toward(character: CharacterState, profile: MonsterCombatProfile) -> list[str]:
    distance = max(0, int(character.combat_distance_ft or 0))
    if distance <= MELEE_REACH_FT:
        return []
    step = min(profile.speed_ft, distance - MELEE_REACH_FT)
    if step <= 0:
        return []
    character.combat_distance_ft = distance - step
    return [f"{profile.template_key.replace('_', ' ').title()} closes {step} ft (now {character.combat_distance_ft} ft)."]


def enemy_retreat_from_melee(character: CharacterState, profile: MonsterCombatProfile, *, target_ft: int = 30) -> list[str]:
    distance = max(0, int(character.combat_distance_ft or 0))
    if distance >= target_ft:
        return []
    step = min(profile.speed_ft, target_ft - distance)
    character.combat_distance_ft = distance + step
    return [f"{profile.template_key.replace('_', ' ').title()} backs away {step} ft (now {character.combat_distance_ft} ft)."]


def enemy_can_melee_attack(character: CharacterState) -> bool:
    return max(0, int(character.combat_distance_ft or 0)) <= MELEE_REACH_FT


def enemy_can_ranged_attack(character: CharacterState, profile: MonsterCombatProfile) -> bool:
    if profile.ranged_long_ft <= 0:
        return False
    distance = max(0, int(character.combat_distance_ft or 0))
    return distance <= profile.ranged_long_ft


def positioning_facts(character: CharacterState) -> dict:
    return {
        "distance_ft": max(0, int(character.combat_distance_ft or 0)),
        "movement_remaining_ft": movement_remaining(character),
        "speed_ft": int(character.speed or 30),
    }
