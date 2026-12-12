"""CI kotva: SRD layer 2 classes — pin + Ch1 MVP hooks (GENERATED).

Regenerate — do not hand-edit counts:

    PYTHONPATH=. python scripts/extract_srd51_class_layer.py
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from app.engine import srd_class_facts
from app.engine.ruleset_v1 import MVP_CLASSES

pytestmark = pytest.mark.regress

REPO = Path(__file__).resolve().parents[1]
ARTIFACT_PATH = REPO / "data" / "srd" / "srd51_class_hooks.json"

_EXPECTED_PIN_CLASS_COUNT = 12
_EXPECTED_MVP_PLAYABLE_COUNT = 4
_EXPECTED_REFERENCE_ONLY_COUNT = 8
_CHAPTER_ONE_MVP_CLASSES = ("cleric", "fighter", "rogue", "wizard")
_FIGHTER_FEATURE_HOOKS = ("second_wind", "use_action_surge", "fighting_style_dueling", "extra_attack")


def test_class_artifact_schema():
    data = json.loads(ARTIFACT_PATH.read_text(encoding="utf-8"))
    assert data["schema"] == "srd_class_layer_v1"
    assert data["pin_catalog_count"] == _EXPECTED_PIN_CLASS_COUNT
    assert data["mvp_playable_count"] == _EXPECTED_MVP_PLAYABLE_COUNT
    assert data["reference_only_count"] == _EXPECTED_REFERENCE_ONLY_COUNT
    assert len(data["classes"]) == _EXPECTED_PIN_CLASS_COUNT
    assert ARTIFACT_PATH.stat().st_size > 2000


def test_class_facts_counts_match_artifact():
    assert srd_class_facts.pin_class_count() == _EXPECTED_PIN_CLASS_COUNT
    assert srd_class_facts.mvp_playable_count() == _EXPECTED_MVP_PLAYABLE_COUNT
    assert srd_class_facts.reference_only_count() == _EXPECTED_REFERENCE_ONLY_COUNT


def test_chapter_one_mvp_classes_match_hooks():
    assert tuple(srd_class_facts.chapter_one_mvp_classes()) == _CHAPTER_ONE_MVP_CLASSES
    assert frozenset(srd_class_facts.chapter_one_mvp_classes()) == MVP_CLASSES


def test_mvp_class_facts_resolve_from_layer():
    fighter = srd_class_facts.resolve_class_facts_from_pin("fighter")
    assert fighter is not None
    assert fighter.hit_die == 10
    assert fighter.saving_throw_proficiencies == ("strength", "constitution")
    wizard = srd_class_facts.resolve_class_facts_from_pin("wizard")
    assert wizard is not None
    assert wizard.spellcasting_ability == "intelligence"


def test_mvp_feature_hooks_on_layer_records():
    hooks = srd_class_facts.mvp_engine_feature_hooks("fighter")
    assert tuple(hooks) == _FIGHTER_FEATURE_HOOKS
    rec = srd_class_facts.class_layer_record("barbarian")
    assert rec.classification == "reference_only"
    assert rec.engine_feature_hooks == ()


def test_class_pin_coverage_report_matches_layer():
    report = srd_class_facts.compute_class_pin_coverage()
    assert report.pin_class_count == _EXPECTED_PIN_CLASS_COUNT
    assert report.mvp_class_count == _EXPECTED_MVP_PLAYABLE_COUNT
    assert report.mvp_with_pin_facts == _EXPECTED_MVP_PLAYABLE_COUNT
