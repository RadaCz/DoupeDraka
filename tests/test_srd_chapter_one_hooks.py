"""CI kotva: Chapter One hooks JSON ↔ engine constants (no dual authority on spine keys)."""

from __future__ import annotations

import json
from pathlib import Path

from app.engine.chapter_one_srd_data import (
    BANDIT_CAMP_SOCIAL_DC,
    BANDIT_CAMP_SOCIAL_SKILL_KEYS,
    BANDIT_CAMP_STEALTH_DC,
    BANDIT_CAMP_STEALTH_SKILL_KEY,
    BANDIT_SHRINE_EVIDENCE_FLAG,
    CHAPTER_ONE_BANDIT_CAPTAIN_COMBAT,
    CHAPTER_ONE_BANDIT_MONSTER_KEYS,
    CHAPTER_ONE_MVP_CLASS_KEYS,
    FLAG_BANDIT_CAMP_ALERTED,
    FLAG_BANDIT_CAPTAIN_STASH_LOOTED,
    FLAG_BANDIT_SOCIAL_CHALLENGE_DONE,
    FLAG_BANDIT_STEALTH_CHALLENGE_DONE,
    HEALING_POTION_ITEM_KEY,
)
from app.engine.srd_chapter_one_facts import (
    BANDIT_CAPTAIN_FAIL_FORWARD_FLAGS,
    BANDIT_CAPTAIN_FULL_TEMPLATE_KEY,
    BANDIT_CAPTAIN_UNDERLEVEL_TEMPLATE_KEY,
    CHAPTER_ONE_BANDIT_CAMP_LOCATION,
    hooks_flag_keys_match_python_constants,
)

REPO = Path(__file__).resolve().parents[1]
HOOKS_PATH = REPO / "data" / "srd" / "srd51_chapter_one_hooks.json"


def test_chapter_one_hooks_json_exists_and_schema():
    data = json.loads(HOOKS_PATH.read_text(encoding="utf-8"))
    assert data["schema"] == "chapter_one_engine_hooks_v1"
    assert HOOKS_PATH.stat().st_size > 200


def test_bandit_camp_hooks_match_engine_constants():
    data = json.loads(HOOKS_PATH.read_text(encoding="utf-8"))["bandit_camp"]
    assert data["location"] == CHAPTER_ONE_BANDIT_CAMP_LOCATION
    assert data["stealth_dc"] == BANDIT_CAMP_STEALTH_DC == 13
    assert data["social_dc"] == BANDIT_CAMP_SOCIAL_DC == 14
    assert tuple(data["social_skills"]) == BANDIT_CAMP_SOCIAL_SKILL_KEYS
    assert data["stealth_skill"] == BANDIT_CAMP_STEALTH_SKILL_KEY
    assert data["evidence_flag"] == BANDIT_SHRINE_EVIDENCE_FLAG
    assert data["stealth_done_flag"] == FLAG_BANDIT_STEALTH_CHALLENGE_DONE
    assert data["social_done_flag"] == FLAG_BANDIT_SOCIAL_CHALLENGE_DONE
    assert data["alerted_flag"] == FLAG_BANDIT_CAMP_ALERTED
    assert data["captain_stash_looted_flag"] == FLAG_BANDIT_CAPTAIN_STASH_LOOTED


def test_bandit_captain_combat_hooks_match_encounters_catalog():
    combat = CHAPTER_ONE_BANDIT_CAPTAIN_COMBAT
    assert combat["full_template_key"] == BANDIT_CAPTAIN_FULL_TEMPLATE_KEY == "bandit_captain"
    assert combat["underlevel_template_key"] == BANDIT_CAPTAIN_UNDERLEVEL_TEMPLATE_KEY
    assert frozenset(combat["fail_forward_done_flags"]) == BANDIT_CAPTAIN_FAIL_FORWARD_FLAGS
    assert BANDIT_CAPTAIN_FAIL_FORWARD_FLAGS == frozenset(
        {FLAG_BANDIT_STEALTH_CHALLENGE_DONE, FLAG_BANDIT_SOCIAL_CHALLENGE_DONE}
    )


def test_p0_bandit_monsters_and_mvp_classes_from_hooks():
    data = json.loads(HOOKS_PATH.read_text(encoding="utf-8"))
    assert frozenset(data["p0_bandit_monsters"]) == CHAPTER_ONE_BANDIT_MONSTER_KEYS
    assert frozenset(data["mvp_classes"]) == CHAPTER_ONE_MVP_CLASS_KEYS


def test_healing_potion_item_key_hooks():
    potion = json.loads(HOOKS_PATH.read_text(encoding="utf-8"))["healing_potion"]
    assert potion["item_key"] == HEALING_POTION_ITEM_KEY == "healing_potion"
    assert potion["pin_equipment_index"] == "potion-of-healing"


def test_economy_surcharge_flag_vocabulary_matches_python():
    assert hooks_flag_keys_match_python_constants()