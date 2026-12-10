"""Chapter One P0 SRD spine — declarative keys only (vertical slice #2).

Maps ENGINE_EXTENSION_MAP P0 rows onto engine constants. Does not resolve mechanics;
authoritative behavior stays in encounters, skill_challenges, economy_balance, moral_choices.
"""

from __future__ import annotations

from .economy_balance import (
    BANDIT_OWED_POTION_SURCHARGE_GP,
    FLAG_MC_BANDIT_OWED,
    HEALING_POTION_PRICE_GP,
    HEALING_POTION_SELLBACK_GP,
)
from .encounters import MONSTERS
from .ruleset_v1 import MVP_CLASSES

# --- MVP classes (4/12 SRD; full creation support in ruleset_v1) ---
CHAPTER_ONE_MVP_CLASS_KEYS: frozenset[str] = MVP_CLASSES

# --- Bandit camp monsters (encounters.MONSTERS templates) ---
CHAPTER_ONE_BANDIT_MONSTER_KEYS: frozenset[str] = frozenset(
    {"bandit", "bandit_captain", "bandit_captain_alerted"}
)

# --- Bandit camp skill challenge DCs (Phase 3A Open Intent) ---
BANDIT_CAMP_STEALTH_DC = 13
BANDIT_CAMP_SOCIAL_DC = 14
BANDIT_CAMP_SOCIAL_SKILL_KEYS: tuple[str, ...] = (
    "Persuasion",
    "Deception",
    "Intimidation",
)

# --- Healing potion item + Nib economy hooks (data keys; pricing in economy_balance) ---
HEALING_POTION_ITEM_KEY = "healing_potion"
CHAPTER_ONE_HEALING_POTION_ECONOMY = {
    "base_price_gp": HEALING_POTION_PRICE_GP,
    "sellback_gp": HEALING_POTION_SELLBACK_GP,
    "owed_flag": FLAG_MC_BANDIT_OWED,
    "owed_surcharge_gp": BANDIT_OWED_POTION_SURCHARGE_GP,
}

# --- Wounded bandit moral catalog flags (narrative hook; not a MONSTERS entry) ---
MORAL_WOUNDED_BANDIT_SEEN_FLAG = "mc_wounded_bandit_seen"
MORAL_WOUNDED_BANDIT_OUTCOME_FLAGS: frozenset[str] = frozenset(
    {
        "mc_helped_bandit",
        "mc_refused_bandit",
    }
)
MORAL_WOUNDED_BANDIT_AFTERMATH_FLAGS: frozenset[str] = frozenset(
    {
        "mc_bandit_runner_cache_found",
        "mc_bandit_slip_pressed",
        "mc_bandit_refuse_scrap_taken",
        "mc_bandit_refuse_iou_collected",
        FLAG_MC_BANDIT_OWED,
    }
)

# --- Bandit camp evidence spine (social → vault brief) ---
BANDIT_SHRINE_EVIDENCE_FLAG = "bandit_shrine_evidence"


def chapter_one_p0_monsters_registered() -> bool:
    """All P0 bandit templates exist in encounters.MONSTERS."""
    return all(key in MONSTERS for key in CHAPTER_ONE_BANDIT_MONSTER_KEYS)


def chapter_one_p0_summary() -> dict:
    """Read-only inventory for tests, director hints, and extension map audits."""
    return {
        "mvp_classes": sorted(CHAPTER_ONE_MVP_CLASS_KEYS),
        "bandit_monsters": sorted(CHAPTER_ONE_BANDIT_MONSTER_KEYS),
        "bandit_camp_stealth_dc": BANDIT_CAMP_STEALTH_DC,
        "bandit_camp_social_dc": BANDIT_CAMP_SOCIAL_DC,
        "bandit_camp_social_skills": list(BANDIT_CAMP_SOCIAL_SKILL_KEYS),
        "healing_potion_item_key": HEALING_POTION_ITEM_KEY,
        "healing_potion_economy": dict(CHAPTER_ONE_HEALING_POTION_ECONOMY),
        "moral_wounded_bandit_seen": MORAL_WOUNDED_BANDIT_SEEN_FLAG,
        "moral_wounded_bandit_outcomes": sorted(MORAL_WOUNDED_BANDIT_OUTCOME_FLAGS),
        "moral_wounded_bandit_aftermath": sorted(MORAL_WOUNDED_BANDIT_AFTERMATH_FLAGS),
        "bandit_shrine_evidence_flag": BANDIT_SHRINE_EVIDENCE_FLAG,
    }