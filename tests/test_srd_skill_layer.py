"""CI kotva: SRD layer 2 skills — pin + Ch1 DC hooks (GENERATED).

Regenerate — do not hand-edit counts:

    PYTHONPATH=. python scripts/extract_srd51_skill_layer.py
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from app.engine import srd_skill_facts
from app.engine.character_creation import SKILL_ABILITIES
from app.engine.srd_chapter_one_facts import (
    BANDIT_CAMP_SOCIAL_DC,
    BANDIT_CAMP_SOCIAL_DC_ALERTED_BONUS,
    BANDIT_CAMP_SOCIAL_SKILL_KEYS,
    BANDIT_CAMP_STEALTH_DC,
    BANDIT_CAMP_STEALTH_SKILL_KEY,
)

pytestmark = pytest.mark.regress

REPO = Path(__file__).resolve().parents[1]
ARTIFACT_PATH = REPO / "data" / "srd" / "srd51_skill_hooks.json"

_EXPECTED_PIN_SKILL_COUNT = 18
_EXPECTED_CHAPTER_ONE_HOOKED_COUNT = 4
_EXPECTED_STEALTH_DC = 13
_EXPECTED_SOCIAL_DC = 14
_EXPECTED_SOCIAL_ALERTED_BONUS = 2
_CHAPTER_ONE_SOCIAL_SKILLS = ("Persuasion", "Deception", "Intimidation")


def test_skill_artifact_schema():
    data = json.loads(ARTIFACT_PATH.read_text(encoding="utf-8"))
    assert data["schema"] == "srd_skill_layer_v1"
    assert data["pin_catalog_count"] == _EXPECTED_PIN_SKILL_COUNT
    assert data["chapter_one_hooked_skill_count"] == _EXPECTED_CHAPTER_ONE_HOOKED_COUNT
    assert len(data["skills"]) == _EXPECTED_PIN_SKILL_COUNT
    assert ARTIFACT_PATH.stat().st_size > 2000


def test_skill_facts_counts_match_artifact():
    assert srd_skill_facts.pin_skill_count() == _EXPECTED_PIN_SKILL_COUNT
    assert srd_skill_facts.chapter_one_hooked_skill_count() == _EXPECTED_CHAPTER_ONE_HOOKED_COUNT


def test_chapter_one_bandit_camp_dcs_match_layer():
    camp = srd_skill_facts.chapter_one_bandit_camp_hooks()
    assert camp.stealth_skill == BANDIT_CAMP_STEALTH_SKILL_KEY
    assert camp.stealth_dc == _EXPECTED_STEALTH_DC == BANDIT_CAMP_STEALTH_DC == 13
    assert camp.social_dc == _EXPECTED_SOCIAL_DC == BANDIT_CAMP_SOCIAL_DC == 14
    assert camp.social_dc_alerted_bonus == _EXPECTED_SOCIAL_ALERTED_BONUS == BANDIT_CAMP_SOCIAL_DC_ALERTED_BONUS
    assert tuple(camp.social_skills) == _CHAPTER_ONE_SOCIAL_SKILLS == BANDIT_CAMP_SOCIAL_SKILL_KEYS


def test_skill_abilities_match_character_creation():
    for skill_name, ability in SKILL_ABILITIES.items():
        assert srd_skill_facts.skill_ability_from_layer(skill_name) == ability


def test_chapter_one_hooks_on_stealth_and_social_skills():
    stealth = srd_skill_facts.skill_layer_record("stealth")
    assert stealth.engine_skill_name == "Stealth"
    assert "bandit_camp_stealth" in stealth.chapter_one_hooks
    for social in _CHAPTER_ONE_SOCIAL_SKILLS:
        pin_index = srd_skill_facts.pin_index_for_engine_skill(social)
        rec = srd_skill_facts.skill_layer_record(pin_index)
        assert "bandit_camp_social" in rec.chapter_one_hooks


def test_skill_pin_coverage_report_matches_layer():
    report = srd_skill_facts.compute_skill_pin_coverage()
    assert report.pin_skill_count == _EXPECTED_PIN_SKILL_COUNT
    assert report.engine_skill_count == len(SKILL_ABILITIES)
    assert report.engine_with_pin_abilities == _EXPECTED_PIN_SKILL_COUNT
