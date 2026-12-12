"""CI kotva: SRD layer 2 monsters — Chapter One templates (GENERATED).

Regenerate — do not hand-edit counts:

    PYTHONPATH=. python scripts/extract_srd51_monster_layer.py
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from app.engine import srd_monster_facts
from app.engine.encounters import MONSTERS
from app.engine.srd_monster_traits import compute_monster_pin_coverage, resolve_monster_combat_facts_from_pin

pytestmark = pytest.mark.regress

REPO = Path(__file__).resolve().parents[1]
ARTIFACT_PATH = REPO / "data" / "srd" / "srd51_monster_hooks.json"

_EXPECTED_ENGINE_TEMPLATE_COUNT = 17
_EXPECTED_PIN_MATCHED_COUNT = 15
_EXPECTED_HOUSE_COUNT = 2
_EXPECTED_PIN_CATALOG_COUNT = 334
_P0_BANDIT_MONSTERS = ("bandit", "bandit_captain", "bandit_captain_alerted")


def test_monster_artifact_schema():
    data = json.loads(ARTIFACT_PATH.read_text(encoding="utf-8"))
    assert data["schema"] == "srd_monster_layer_v1"
    assert data["engine_template_count"] == _EXPECTED_ENGINE_TEMPLATE_COUNT
    assert data["engine_pin_matched_count"] == _EXPECTED_PIN_MATCHED_COUNT
    assert data["engine_house_without_pin_count"] == _EXPECTED_HOUSE_COUNT
    assert data["pin_catalog_count"] == _EXPECTED_PIN_CATALOG_COUNT
    assert len(data["monster_templates"]) == _EXPECTED_ENGINE_TEMPLATE_COUNT
    assert ARTIFACT_PATH.stat().st_size > 1500


def test_monster_facts_counts_match_artifact():
    assert srd_monster_facts.engine_template_count() == _EXPECTED_ENGINE_TEMPLATE_COUNT
    assert srd_monster_facts.engine_pin_matched_count() == _EXPECTED_PIN_MATCHED_COUNT
    assert srd_monster_facts.pin_catalog_count() == _EXPECTED_PIN_CATALOG_COUNT


def test_every_monsters_key_has_layer_record():
    for key in MONSTERS:
        rec = srd_monster_facts.monster_template_record(key)
        assert rec.engine_key == key


def test_p0_bandit_hooks_match_chapter_one():
    hooks = srd_monster_facts.chapter_one_p0_bandit_monsters()
    assert tuple(hooks) == _P0_BANDIT_MONSTERS


def test_pin_coverage_report_matches_layer():
    report = compute_monster_pin_coverage()
    assert report.engine_template_count == _EXPECTED_ENGINE_TEMPLATE_COUNT
    assert report.pin_row_match_count == _EXPECTED_PIN_MATCHED_COUNT
    assert report.house_without_pin == _EXPECTED_HOUSE_COUNT


def test_goblin_pin_facts_resolve_via_traits():
    facts = resolve_monster_combat_facts_from_pin("goblin")
    assert facts is not None
    assert facts.pin_index == "goblin"
    assert facts.primary_melee is not None


def test_house_templates_have_no_pin_in_layer():
    for key in srd_monster_facts.engine_keys_without_pin():
        rec = srd_monster_facts.monster_template_record(key)
        assert rec.pin_index is None
        assert rec.classification == "house_template"
