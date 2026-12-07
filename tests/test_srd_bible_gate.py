"""Checked-in SRD domain extracts must exist and carry real entries.

The PDF is gitignored. This does not re-read it and does not accept a raw
page dump.
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest

pytestmark = pytest.mark.regress

REPO = Path(__file__).resolve().parents[1]
SRD = REPO / "data" / "srd"


def _load(name: str) -> dict:
    path = SRD / name
    assert path.is_file(), name
    assert path.stat().st_size > 500, name
    return json.loads(path.read_text(encoding="utf-8"))


def test_srd_bible_domains_are_structured_entries():
    assert not (SRD / "srd51_pages.json").exists()
    manifest = _load("srd51_bible_manifest.json")
    assert manifest["source_pdf"] == "SRD_CC_v5.1.pdf"
    found = {item["name"] for item in manifest["sections_found"]}
    assert {"Races", "Equipment", "Spells", "Magic Items", "Monsters", "Conditions"} <= found

    spells = _load("srd51_spells.json")["spells"]
    fireball = spells["fireball"]
    assert fireball["level"] == 3
    assert fireball["school"] == "evocation"
    assert fireball["casting_time"] == "1 action"
    assert "explosion of flame" in fireball["description"]
    assert len(spells) >= 200

    equipment = _load("srd51_equipment.json")["equipment"]
    longsword = next(item for item in equipment["weapons"] if item["name"] == "Longsword")
    assert longsword["damage"] == "1d8"
    assert longsword["damage_type"] == "slashing"
    assert longsword["cost"] == "15 gp"
    assert len(equipment["weapons"]) >= 30
    assert len(equipment["armor"]) >= 10
    assert any(item["name"] == "Acid" for item in equipment["adventuring_gear"])

    races = _load("srd51_races.json")["races"]
    assert "Ability Score Increase" in races["dwarf"]["description"]
    assert "elf" in races

    classes = _load("srd51_classes.json")["classes"]
    assert len(classes) == 12
    assert classes["barbarian"]["hit_dice"] == "1d12"
    assert classes["wizard"]["hit_dice"] == "1d6"

    monsters = _load("srd51_monsters.json")["monsters"]
    goblin = monsters["goblin"]
    assert goblin["armor_class"].startswith("15")
    assert goblin["hit_points"].startswith("7")
    assert "neutral evil" in goblin["type_line"]
    assert len(monsters) >= 100

    items = _load("srd51_magic_items.json")["magic_items"]
    assert "bag of holding" in items
    assert "uncommon" in items["bag of holding"]["item_type"].casefold()
    assert len(items) >= 50

    skills = _load("srd51_skills.json")["skills"]
    assert len(skills) == 18
    assert "climbing" in skills["athletics"]["description"]

    combat = _load("srd51_combat.json")["rules"]
    assert "opportunity attacks" in combat
    assert len(combat) >= 8

    conditions = _load("srd51_conditions_damage.json")
    assert "blinded" in conditions["conditions"]
    assert "fire" in conditions["damage_types"]
