"""Chapter One spine hooks loaded from ``data/srd/srd51_chapter_one_hooks.json``.

Quest-flag strings and Chapter One scene DCs are declared here so engine modules
do not duplicate literals. House economy amounts and monster templates remain in
``economy_balance`` / ``encounters``.
"""

from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path

_REPO = Path(__file__).resolve().parents[2]
_HOOKS_PATH = _REPO / "data" / "srd" / "srd51_chapter_one_hooks.json"


@lru_cache(maxsize=1)
def chapter_one_hooks_artifact() -> dict:
    data = json.loads(_HOOKS_PATH.read_text(encoding="utf-8"))
    assert data.get("schema") == "chapter_one_engine_hooks_v1"
    return data


def _bandit_camp() -> dict:
    block = chapter_one_hooks_artifact()["bandit_camp"]
    assert isinstance(block, dict)
    return block


def _captain_combat() -> dict:
    block = chapter_one_hooks_artifact()["bandit_captain_combat"]
    assert isinstance(block, dict)
    return block


def _healing_potion() -> dict:
    block = chapter_one_hooks_artifact()["healing_potion"]
    assert isinstance(block, dict)
    return block


def _goblin_market() -> dict:
    block = chapter_one_hooks_artifact()["goblin_market"]
    assert isinstance(block, dict)
    return block


# --- Bandit camp (skill challenges + evidence) ---
CHAPTER_ONE_BANDIT_CAMP_LOCATION: str = _bandit_camp()["location"]
BANDIT_CAMP_STEALTH_SKILL_KEY: str = _bandit_camp()["stealth_skill"]
BANDIT_CAMP_STEALTH_DC: int = int(_bandit_camp()["stealth_dc"])
BANDIT_CAMP_SOCIAL_DC: int = int(_bandit_camp()["social_dc"])
BANDIT_CAMP_SOCIAL_SKILL_KEYS: tuple[str, ...] = tuple(_bandit_camp()["social_skills"])
BANDIT_CAMP_SOCIAL_DC_ALERTED_BONUS: int = int(_bandit_camp()["social_dc_alerted_bonus"])
BANDIT_SHRINE_EVIDENCE_FLAG: str = _bandit_camp()["evidence_flag"]
FLAG_BANDIT_STEALTH_CHALLENGE_DONE: str = _bandit_camp()["stealth_done_flag"]
FLAG_BANDIT_SOCIAL_CHALLENGE_DONE: str = _bandit_camp()["social_done_flag"]
FLAG_BANDIT_CAMP_ALERTED: str = _bandit_camp()["alerted_flag"]
FLAG_BANDIT_CAPTAIN_STASH_LOOTED: str = _bandit_camp()["captain_stash_looted_flag"]

# --- Bandit captain combat gate (encounters + service attack routing) ---
CHAPTER_ONE_BANDIT_CAPTAIN_COMBAT: dict[str, object] = dict(_captain_combat())
BANDIT_CAPTAIN_FULL_TEMPLATE_KEY: str = str(_captain_combat()["full_template_key"])
BANDIT_CAPTAIN_UNDERLEVEL_TEMPLATE_KEY: str = str(_captain_combat()["underlevel_template_key"])
BANDIT_CAPTAIN_FAIL_FORWARD_FLAGS: frozenset[str] = frozenset(_captain_combat()["fail_forward_done_flags"])

# --- Economy / shop item key (SRD item; gp in economy_balance) ---
HEALING_POTION_ITEM_KEY: str = _healing_potion()["item_key"]
NIB_BELL_SOCIAL_DC: int = int(_goblin_market()["nib_bell_social_dc"])

# --- Quest-flag vocabulary (economy + moral; amounts elsewhere) ---
FLAG_MC_BANDIT_OWED = "mc_bandit_owed"
FLAG_MC_HELPED_BANDIT = "mc_helped_bandit"
FLAG_MC_REFUSED_BANDIT = "mc_refused_bandit"
FLAG_MC_BANDIT_REFUSE_IOU_COLLECTED = "mc_bandit_refuse_iou_collected"
FLAG_MC_TOOK_ALTAR_GOLD = "mc_took_altar_gold"
FLAG_MC_ALTAR_COINS_WASHED = "mc_altar_coins_washed"
FLAG_MC_ABANDONED_PRISONER = "mc_abandoned_prisoner"
FLAG_MC_FREED_PRISONER = "mc_freed_prisoner"
FLAG_MC_FREED_PRISONER_NOISY = "mc_freed_prisoner_noisy"
FLAG_BELL_MARKET_RUMOR = "bell_market_rumor"
FLAG_BELL_QUEST_ACCEPTED = "bell_quest_accepted"
FLAG_NIB_BELL_PERSUASION_FAILED = "nib_bell_persuasion_failed"
FLAG_NIB_BELL_DECEPTION_USED = "nib_bell_deception_used"
FLAG_NIB_BELL_INTIMIDATION_USED = "nib_bell_intimidation_used"
FLAG_NIB_BELL_PERSUADED = "nib_bell_persuaded"
FLAG_NIB_LEDGER_TRADED_FOR_BELL = "nib_ledger_traded_for_bell"
FLAG_CHAPTER_ONE_COMPLETE = "chapter_one_complete"
FLAG_RIVER_CHAIN_SECURED = "river_chain_secured"
FLAG_NIB_SHOP_HEALING_POTION_BOUGHT = "nib_shop_healing_potion_bought"
FLAG_NIB_SHOP_SHORTSWORD_PLUS_1_BOUGHT = "nib_shop_shortsword_plus_1_bought"
FLAG_CALDUS_RESPECT_HEAL_USED = "caldus_respect_heal_used"
FLAG_VAULT_UNLOCKED = "vault_unlocked"

CHAPTER_ONE_ECONOMY_SURCHARGE_FLAG_KEYS: frozenset[str] = frozenset(
    chapter_one_hooks_artifact()["quest_flags"]["economy_surcharge"]
)
CHAPTER_ONE_HOUSE_NARRATIVE_FLAG_KEYS: frozenset[str] = frozenset(
    chapter_one_hooks_artifact()["quest_flags"]["house_narrative"]
)


def hooks_flag_keys_match_python_constants() -> bool:
    """JSON economy_surcharge rows must match declared FLAG_MC_* strings."""
    expected = {
        FLAG_MC_BANDIT_OWED,
        FLAG_MC_REFUSED_BANDIT,
        FLAG_MC_BANDIT_REFUSE_IOU_COLLECTED,
        FLAG_MC_HELPED_BANDIT,
        FLAG_MC_TOOK_ALTAR_GOLD,
        FLAG_MC_ALTAR_COINS_WASHED,
        FLAG_MC_ABANDONED_PRISONER,
        FLAG_BELL_MARKET_RUMOR,
        FLAG_BELL_QUEST_ACCEPTED,
        FLAG_CHAPTER_ONE_COMPLETE,
    }
    return expected == CHAPTER_ONE_ECONOMY_SURCHARGE_FLAG_KEYS
