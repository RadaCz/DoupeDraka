"""CI kotva: SRD layer 2 equipment (GENERATED).

Regenerate — do not hand-edit counts or id lists:

    PYTHONPATH=. python scripts/extract_srd51_equipment_layer.py
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from app.engine import srd_equipment_facts
from app.engine.equipment import ARMORS, SHIELD_KEY, WEAPONS

pytestmark = pytest.mark.regress

REPO = Path(__file__).resolve().parents[1]
ARTIFACT_PATH = REPO / "data" / "srd" / "srd51_equipment_hooks.json"

_EXPECTED_PIN_EQUIPMENT_COUNT = 237
_EXPECTED_PIN_WEAPON_COUNT = 36
_EXPECTED_PIN_ARMOR_COUNT = 13
_EXPECTED_PDF_MATCHED_COUNT = 73
_ENGINE_WEAPON_KEYS = (
        "dagger",
        "handaxe",
        "heavy_crossbow",
        "javelin",
        "light_crossbow",
        "longbow",
        "longsword",
        "mace",
        "quarterstaff",
        "rapier",
        "scimitar",
        "shortbow",
        "shortsword",
        "spear"
)
_ENGINE_ARMOR_KEYS = (
        "chain_mail",
        "leather_armor",
        "scale_mail",
        "studded_leather",
        "shield"
)


def test_equipment_artifact_schema():
    data = json.loads(ARTIFACT_PATH.read_text(encoding="utf-8"))
    assert data["schema"] == "srd_equipment_layer_v1"
    assert data["pin_equipment_count"] == _EXPECTED_PIN_EQUIPMENT_COUNT
    assert data["pin_weapon_count"] == _EXPECTED_PIN_WEAPON_COUNT
    assert data["pin_armor_count"] == _EXPECTED_PIN_ARMOR_COUNT
    assert data["pdf_matched_count"] == _EXPECTED_PDF_MATCHED_COUNT
    assert ARTIFACT_PATH.stat().st_size > 2000


def test_equipment_facts_counts_match_artifact():
    assert srd_equipment_facts.pin_equipment_count() == _EXPECTED_PIN_EQUIPMENT_COUNT
    assert srd_equipment_facts.pin_weapon_count() == _EXPECTED_PIN_WEAPON_COUNT
    assert srd_equipment_facts.pin_armor_count() == _EXPECTED_PIN_ARMOR_COUNT


def test_engine_weapons_resolve_from_layer():
    for key in _ENGINE_WEAPON_KEYS:
        if key == "unarmed":
            continue
        facts = srd_equipment_facts.resolve_weapon_from_pin(key)
        assert facts is not None, key
        assert facts.damage_dice
        assert facts.damage_dice == WEAPONS[key].damage


def test_engine_armors_resolve_from_layer():
    for key in _ENGINE_ARMOR_KEYS:
        facts = srd_equipment_facts.resolve_armor_from_pin(key)
        assert facts is not None, key
        if key != SHIELD_KEY:
            assert facts.base_ac == ARMORS[key].base_ac


def test_longsword_layer_record_matches_pin_damage():
    facts = srd_equipment_facts.resolve_weapon_from_pin("longsword")
    assert facts is not None
    assert facts.damage_dice == "1d8"
    assert facts.damage_type == "slashing"
    rec = srd_equipment_facts.equipment_record("longsword")
    assert rec.kind == "weapon"
    assert rec.damage_dice == "1d8"


def test_scimitar_finesse_from_layer_properties():
    assert srd_equipment_facts.weapon_is_finesse_from_pin("scimitar") is True


def test_chapter_one_healing_potion_hook():
    hooks = srd_equipment_facts.chapter_one_equipment_hooks()
    assert hooks.get("healing_potion") == "potion-of-healing"


def test_light_crossbow_engine_alias_pin_index():
    facts = srd_equipment_facts.resolve_weapon_from_pin("light_crossbow")
    assert facts is not None
    assert facts.pin_index == "crossbow-light"
