"""2024 DMG per-character encounter XP budgets (Low / Moderate / High).

Fight Club / Kobold-style checks compare **adjusted** encounter XP (2014 group
multiplier on ``encounters.MONSTERS`` house rewards) against summed per-PC
2024 budgets. Solo Chapter One uses party size 1 unless a label says otherwise.

Research lineage: owner Game SRD AI docs session ``695f7ab0-2c98-486e-b828-e4d28a99a3b0``.
"""

from __future__ import annotations

from app.engine.encounters import MONSTERS, resolve_template
from app.engine.tools import group_multiplier

# Per character, PHB/DMG 2024 encounter building budgets (XP).
BUDGET_PER_CHARACTER_2024: dict[int, dict[str, int]] = {
    1: {"low": 50, "moderate": 75, "high": 100},
    2: {"low": 100, "moderate": 150, "high": 200},
    3: {"low": 150, "moderate": 225, "high": 400},
    4: {"low": 250, "moderate": 375, "high": 500},
    5: {"low": 500, "moderate": 750, "high": 1100},
}

Band = str  # below_low | low | moderate | high | above_high


def _row_for_level(level: int) -> dict[str, int]:
    if level in BUDGET_PER_CHARACTER_2024:
        return BUDGET_PER_CHARACTER_2024[level]
    # Scale linearly from level 5 row for table overflow (calculator parity).
    base = BUDGET_PER_CHARACTER_2024[5]
    scale = level - 4
    return {k: v * scale for k, v in base.items()}


def party_budget_2024(party_levels: list[int]) -> dict[str, int]:
    if not party_levels:
        raise ValueError("party_levels required")
    totals = {"low": 0, "moderate": 0, "high": 0}
    for level in party_levels:
        if not 1 <= level <= 20:
            raise ValueError(f"level out of range: {level}")
        row = _row_for_level(level)
        for key in totals:
            totals[key] += row[key]
    return totals


def base_encounter_xp(monster_keys: list[str]) -> int:
    if not monster_keys:
        raise ValueError("monster_keys required")
    return sum(MONSTERS[resolve_template(key).key].reward_xp for key in monster_keys)


def adjusted_encounter_xp(monster_keys: list[str]) -> int:
    base = base_encounter_xp(monster_keys)
    return round(base * group_multiplier(len(monster_keys)))


def classify_encounter_2024(party_levels: list[int], monster_keys: list[str]) -> Band:
    adjusted = adjusted_encounter_xp(monster_keys)
    budgets = party_budget_2024(party_levels)
    if adjusted > budgets["high"]:
        return "above_high"
    if adjusted >= budgets["moderate"]:
        return "moderate"
    if adjusted >= budgets["low"]:
        return "low"
    return "below_low"


def band_at_most(actual: Band, ceiling: Band) -> bool:
    order = ("below_low", "low", "moderate", "high", "above_high")
    return order.index(actual) <= order.index(ceiling)


def within_tolerance(adjusted: int, budget_value: int, *, tolerance: int) -> bool:
    return adjusted <= budget_value + tolerance