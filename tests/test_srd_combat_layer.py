"""CI kotva: SRD layer 2 combat — PDF rules + economy hooks (GENERATED).

Regenerate — do not hand-edit counts:

    PYTHONPATH=. python scripts/extract_srd51_combat_layer.py
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from app.engine import srd_combat_facts
from app.engine.combat_action_economy import (
    FLAG_ACTION_USED,
    FLAG_BONUS_USED,
    FLAG_REACTION_USED,
)

pytestmark = pytest.mark.regress

REPO = Path(__file__).resolve().parents[1]
ARTIFACT_PATH = REPO / "data" / "srd" / "srd51_combat_hooks.json"

_EXPECTED_PINNED_RULE_COUNT = 12
_EXPECTED_STANDARD_ACTION_COUNT = 10
_EXPECTED_MODELED_ACTION_COUNT = 7


def test_combat_artifact_schema():
    data = json.loads(ARTIFACT_PATH.read_text(encoding="utf-8"))
    assert data["schema"] == "srd_combat_layer_v1"
    assert data["pinned_rule_count"] == _EXPECTED_PINNED_RULE_COUNT
    assert data["standard_action_count"] == _EXPECTED_STANDARD_ACTION_COUNT
    assert len(data["rules"]) == _EXPECTED_PINNED_RULE_COUNT
    assert ARTIFACT_PATH.stat().st_size > 1500


def test_combat_facts_counts_match_artifact():
    assert srd_combat_facts.pinned_rule_count() == _EXPECTED_PINNED_RULE_COUNT
    assert srd_combat_facts.standard_action_count() == _EXPECTED_STANDARD_ACTION_COUNT
    assert srd_combat_facts.modeled_action_count() == _EXPECTED_MODELED_ACTION_COUNT


def test_economy_slots_align_with_combat_action_economy():
    slots = srd_combat_facts.engine_economy_slots()
    assert slots["action"] == FLAG_ACTION_USED
    assert slots["bonus_action"] == FLAG_BONUS_USED
    assert slots["reaction"] == FLAG_REACTION_USED


def test_opportunity_attack_rule_present():
    rec = srd_combat_facts.combat_rule_record("opportunity attacks")
    assert "opportunity attack" in rec.desc_preview.casefold()


def test_chapter_one_bandit_camp_combat_hooks():
    camp = srd_combat_facts.chapter_one_bandit_camp_combat_hooks()
    assert camp.surprise_rule_key == "surprise"
    assert camp.opportunity_attack_rule_key == "opportunity attacks"
    assert camp.stealth_skill


def test_modeled_attack_maps_to_srd_standard_action():
    modeled = srd_combat_facts.engine_modeled_combat_action("attack")
    assert modeled.economy == "action"
    assert "Attack" in modeled.srd_labels
