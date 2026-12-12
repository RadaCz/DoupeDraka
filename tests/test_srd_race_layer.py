"""CI kotva: SRD layer 2 races — pin + Ch1 MVP hooks (GENERATED).

Regenerate — do not hand-edit counts:

    PYTHONPATH=. python scripts/extract_srd51_race_layer.py
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from app.engine import srd_race_facts
from app.engine.ruleset_v1 import MVP_RACES

pytestmark = pytest.mark.regress

REPO = Path(__file__).resolve().parents[1]
ARTIFACT_PATH = REPO / "data" / "srd" / "srd51_race_hooks.json"

_EXPECTED_PIN_RACE_COUNT = 9
_EXPECTED_MVP_PLAYABLE_COUNT = 4
_EXPECTED_REFERENCE_ONLY_COUNT = 5
_CHAPTER_ONE_MVP_RACES = ("dwarf", "elf", "halfling", "human")
_DWARF_TRAIT_HOOKS = ("darkvision", "dwarven_resilience", "stonecunning", "dwarven_combat_training")


def test_race_artifact_schema():
    data = json.loads(ARTIFACT_PATH.read_text(encoding="utf-8"))
    assert data["schema"] == "srd_race_layer_v1"
    assert data["pin_catalog_count"] == _EXPECTED_PIN_RACE_COUNT
    assert data["mvp_playable_count"] == _EXPECTED_MVP_PLAYABLE_COUNT
    assert data["reference_only_count"] == _EXPECTED_REFERENCE_ONLY_COUNT
    assert len(data["races"]) == _EXPECTED_PIN_RACE_COUNT
    assert ARTIFACT_PATH.stat().st_size > 1500


def test_race_facts_counts_match_artifact():
    assert srd_race_facts.pin_race_count() == _EXPECTED_PIN_RACE_COUNT
    assert srd_race_facts.mvp_playable_count() == _EXPECTED_MVP_PLAYABLE_COUNT
    assert srd_race_facts.reference_only_count() == _EXPECTED_REFERENCE_ONLY_COUNT


def test_chapter_one_mvp_races_match_hooks():
    assert tuple(srd_race_facts.chapter_one_mvp_races()) == _CHAPTER_ONE_MVP_RACES
    assert frozenset(srd_race_facts.chapter_one_mvp_races()) == MVP_RACES


def test_mvp_race_facts_resolve_from_layer():
    dwarf = srd_race_facts.resolve_race_facts_from_pin("dwarf")
    assert dwarf is not None
    assert dwarf.speed_ft == 25
    assert dwarf.size == "Medium"
    assert ("constitution", 2) in dwarf.ability_bonuses
    halfling = srd_race_facts.resolve_race_facts_from_pin("halfling")
    assert halfling is not None
    assert halfling.speed_ft == 25
    assert halfling.size == "Small"


def test_mvp_trait_hooks_on_layer_records():
    hooks = srd_race_facts.mvp_engine_trait_hooks("dwarf")
    assert tuple(hooks) == _DWARF_TRAIT_HOOKS
    rec = srd_race_facts.race_layer_record("dragonborn")
    assert rec.classification == "reference_only"
    assert rec.engine_trait_hooks == ()


def test_race_pin_coverage_report_matches_layer():
    report = srd_race_facts.compute_race_pin_coverage()
    assert report.pin_race_count == _EXPECTED_PIN_RACE_COUNT
    assert report.mvp_race_count == _EXPECTED_MVP_PLAYABLE_COUNT
    assert report.mvp_with_pin_facts == _EXPECTED_MVP_PLAYABLE_COUNT
