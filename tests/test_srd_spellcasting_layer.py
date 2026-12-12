"""CI kotva: SRD layer 2 spellcasting — PDF rules + cast pipeline hooks (GENERATED).

Regenerate — do not hand-edit counts:

    PYTHONPATH=. python scripts/extract_srd51_spellcasting_layer.py
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from app.engine import srd_spellcasting_facts

pytestmark = pytest.mark.regress

REPO = Path(__file__).resolve().parents[1]
ARTIFACT_PATH = REPO / "data" / "srd" / "srd51_spellcasting_hooks.json"

_EXPECTED_PINNED_RULE_COUNT = 9
_EXPECTED_PIPELINE_COUNT = 6


def test_spellcasting_artifact_schema():
    data = json.loads(ARTIFACT_PATH.read_text(encoding="utf-8"))
    assert data["schema"] == "srd_spellcasting_layer_v1"
    assert data["pinned_rule_count"] == _EXPECTED_PINNED_RULE_COUNT
    assert data["engine_modeled_pipeline_count"] == _EXPECTED_PIPELINE_COUNT
    assert len(data["rules"]) == _EXPECTED_PINNED_RULE_COUNT
    assert ARTIFACT_PATH.stat().st_size > 2000


def test_spellcasting_facts_counts_match_artifact():
    assert srd_spellcasting_facts.pinned_rule_count() == _EXPECTED_PINNED_RULE_COUNT
    assert srd_spellcasting_facts.modeled_pipeline_count() == _EXPECTED_PIPELINE_COUNT


def test_spell_slots_rule_present():
    rec = srd_spellcasting_facts.spellcasting_rule_record("spell slots")
    assert rec.name == "Spell Slots"
    assert "limited number of spells" in rec.desc_preview.casefold()


def test_concentration_dc_formula_matches_engine():
    assert (
        srd_spellcasting_facts.concentration_damage_dc_formula()
        == "max(10, damage // 2)"
    )
    pipe = srd_spellcasting_facts.engine_modeled_cast_pipeline("concentration_damage_save")
    assert pipe.dc_formula == "max(10, damage // 2)"


def test_chapter_one_mvp_spellcasters():
    ch1 = srd_spellcasting_facts.chapter_one_spellcasting_hooks()
    assert "cleric" in ch1.mvp_spellcaster_classes
    assert "wizard" in ch1.mvp_spellcaster_classes
    assert ch1.concentration_save_ability == "constitution"
