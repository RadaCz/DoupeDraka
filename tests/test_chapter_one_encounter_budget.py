"""Chapter One labeled encounters vs 2024 per-level XP budgets (solo MVP).

Tolerance notes document intentional house tuning (kobold descent tutorial,
underlevel bandit captain, Bell Warden finale).
"""

from __future__ import annotations

import pytest

from tools.encounter_budget_2024 import (
    adjusted_encounter_xp,
    band_at_most,
    classify_encounter_2024,
    party_budget_2024,
    within_tolerance,
)

pytestmark = pytest.mark.regress


# (id, party_levels, monsters, max_band, optional_moderate_tolerance)
LABELED_ENCOUNTERS: tuple[tuple[str, list[int], list[str], str, int], ...] = (
    (
        "vault_first_descent_kobold",
        [1],
        ["kobold"],
        "low",
        0,
    ),
    (
        "exploration_tier1_solo_bandit",
        [1],
        ["bandit"],
        "moderate",
        0,
    ),
    (
        "bandit_captain_underlevel",
        [1],
        ["bandit_captain_alerted"],
        "moderate",
        10,
    ),
    (
        "bandit_captain_full_l3",
        [3],
        ["bandit_captain"],
        "high",
        25,
    ),
    (
        "bell_warden_finale_l3",
        [3],
        ["bell_warden"],
        "moderate",
        15,
    ),
)


@pytest.mark.parametrize(
    "encounter_id,party_levels,monsters,max_band,tolerance",
    LABELED_ENCOUNTERS,
)
def test_labeled_encounter_within_2024_budget(
    encounter_id: str,
    party_levels: list[int],
    monsters: list[str],
    max_band: str,
    tolerance: int,
):
    band = classify_encounter_2024(party_levels, monsters)
    assert band_at_most(band, max_band), (
        f"{encounter_id}: band {band} exceeds ceiling {max_band} "
        f"(adjusted={adjusted_encounter_xp(monsters)}, "
        f"budgets={party_budget_2024(party_levels)})"
    )
    if tolerance and band == "moderate":
        budgets = party_budget_2024(party_levels)
        adjusted = adjusted_encounter_xp(monsters)
        assert within_tolerance(adjusted, budgets["moderate"], tolerance=tolerance)


def test_kobold_first_descent_stays_below_low_threshold():
    """Tutorial fight: 35 XP adjusted vs 50 low budget at L1 solo."""
    budgets = party_budget_2024([1])
    adjusted = adjusted_encounter_xp(["kobold"])
    assert adjusted < budgets["low"]
    assert classify_encounter_2024([1], ["kobold"]) == "below_low"