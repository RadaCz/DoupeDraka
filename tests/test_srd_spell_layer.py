"""CI kotva: SRD layer 10 spells — Ch1 vertical batch (GENERATED).

Regenerate — do not hand-edit counts:

    PYTHONPATH=. python scripts/extract_srd51_spell_layer.py
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from app.engine import srd_spell_layer_facts
from app.engine.chapter_one_srd_data import (
    CHAPTER_ONE_P1_MODELED_SPELL_KEYS,
    CHAPTER_ONE_P2_SCENE_MODELED_SPELL_KEYS,
    CHAPTER_ONE_PLAYER_FACING_MODELED_SPELL_KEYS,
)

pytestmark = pytest.mark.regress

REPO = Path(__file__).resolve().parents[1]
ARTIFACT_PATH = REPO / "data" / "srd" / "srd51_spell_hooks.json"

_EXPECTED_SPELL_COUNT = 16
_EXPECTED_P1_COUNT = 8
_EXPECTED_P2_COUNT = 8


def test_spell_layer_artifact_schema():
    data = json.loads(ARTIFACT_PATH.read_text(encoding="utf-8"))
    assert data["schema"] == "srd_spell_layer_v1"
    assert data["chapter_one_spell_count"] == _EXPECTED_SPELL_COUNT
    assert data["chapter_one_p1_spine_count"] == _EXPECTED_P1_COUNT
    assert data["chapter_one_p2_scene_count"] == _EXPECTED_P2_COUNT
    assert len(data["spells"]) == _EXPECTED_SPELL_COUNT
    assert ARTIFACT_PATH.stat().st_size > 1500


def test_spell_layer_facts_counts_match_artifact():
    assert srd_spell_layer_facts.chapter_one_spell_count() == _EXPECTED_SPELL_COUNT
    assert srd_spell_layer_facts.chapter_one_p1_spine_count() == _EXPECTED_P1_COUNT
    assert srd_spell_layer_facts.chapter_one_p2_scene_count() == _EXPECTED_P2_COUNT


def test_chapter_one_player_facing_spells_all_modeled_in_layer():
    for name in CHAPTER_ONE_PLAYER_FACING_MODELED_SPELL_KEYS:
        rec = srd_spell_layer_facts.spell_layer_record(name)
        assert rec.effect_modeled is True
        assert rec.engine_spell_name == name


def test_p1_and_p2_tiers_partition_player_facing_spells():
    p1 = srd_spell_layer_facts.spells_for_journey_hook("chapter_one_spine")
    p2 = srd_spell_layer_facts.spells_for_journey_hook("chapter_one_scene")
    assert frozenset(r.engine_spell_name for r in p1) == CHAPTER_ONE_P1_MODELED_SPELL_KEYS
    assert frozenset(r.engine_spell_name for r in p2) == CHAPTER_ONE_P2_SCENE_MODELED_SPELL_KEYS


def test_fire_bolt_pin_metadata_sample():
    rec = srd_spell_layer_facts.spell_layer_record("Fire Bolt")
    assert rec.level == 0
    assert rec.school == "evocation"
    assert rec.journey_hook == "chapter_one_spine"
