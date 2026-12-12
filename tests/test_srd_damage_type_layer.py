"""CI kotva: SRD layer 2 damage types (GENERATED).

Regenerate — do not hand-edit counts or id lists:

    PYTHONPATH=. python scripts/extract_srd51_damage_type_layer.py
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from app.engine import srd_damage_facts
from app.engine.chapter_one_srd_data import CHAPTER_ONE_PLAYER_FACING_MODELED_SPELL_KEYS
from app.engine.srd_catalog import srd_damage_type_ids

pytestmark = pytest.mark.regress

REPO = Path(__file__).resolve().parents[1]
ARTIFACT_PATH = REPO / "data" / "srd" / "srd51_damage_type_hooks.json"

# Generated from artifact at extract time (13 types, 18 spell hooks).
_EXPECTED_DAMAGE_TYPE_COUNT = 13
_EXPECTED_DAMAGE_TYPE_IDS = (
        "acid",
        "bludgeoning",
        "cold",
        "fire",
        "force",
        "lightning",
        "necrotic",
        "piercing",
        "poison",
        "psychic",
        "radiant",
        "slashing",
        "thunder"
)


def test_damage_type_artifact_schema():
    data = json.loads(ARTIFACT_PATH.read_text(encoding="utf-8"))
    assert data["schema"] == "srd_damage_type_layer_v1"
    assert data["damage_type_count"] == _EXPECTED_DAMAGE_TYPE_COUNT
    assert ARTIFACT_PATH.stat().st_size > 400


def test_damage_type_records_match_pin_and_pdf_extract():
    assert srd_damage_facts.damage_type_count() == _EXPECTED_DAMAGE_TYPE_COUNT
    assert frozenset(srd_damage_facts.damage_type_ids()) == frozenset(_EXPECTED_DAMAGE_TYPE_IDS)
    assert srd_damage_type_ids() == frozenset(_EXPECTED_DAMAGE_TYPE_IDS)
    for dtype_id in _EXPECTED_DAMAGE_TYPE_IDS:
        rec = srd_damage_facts.damage_type_record(dtype_id)
        assert rec.index == dtype_id
        assert rec.name.casefold() == dtype_id
        assert rec.definition.strip()
        assert rec.pin_desc.strip()


@pytest.mark.parametrize("damage_type_id", _EXPECTED_DAMAGE_TYPE_IDS)
def test_each_official_damage_type_is_allowed(damage_type_id: str):
    srd_damage_facts.require_damage_type_id(damage_type_id)
    assert srd_damage_facts.damage_type_definition(damage_type_id)


def test_modeled_spell_damage_hooks_in_artifact():
    hooks = srd_damage_facts.modeled_spell_damage_types()
    data = json.loads(ARTIFACT_PATH.read_text(encoding="utf-8"))
    assert hooks == data["modeled_spell_damage_types"]
    for spell, dtype in hooks.items():
        srd_damage_facts.require_damage_type_id(dtype)


def test_chapter_one_player_facing_spell_damage_hooks_only_known_spells():
    hooks = {
        spell: dtype
        for spell, dtype in srd_damage_facts.modeled_spell_damage_types().items()
        if spell in CHAPTER_ONE_PLAYER_FACING_MODELED_SPELL_KEYS
    }
    assert hooks
    for spell, dtype in hooks.items():
        assert spell in CHAPTER_ONE_PLAYER_FACING_MODELED_SPELL_KEYS
        assert dtype in _EXPECTED_DAMAGE_TYPE_IDS


def test_unknown_damage_type_fails_closed():
    with pytest.raises(srd_damage_facts.UnknownDamageTypeError):
        srd_damage_facts.require_damage_type_id("void")
