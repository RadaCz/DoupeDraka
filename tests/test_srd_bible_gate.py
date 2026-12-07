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
    assert {"Races", "Equipment", "Magic Items", "Monsters", "Conditions", "Beyond 1st Level", "Feats", "Adventuring", "Spellcasting", "Traps", "Diseases", "Poisons"} <= found
    assert "Spells" in found or "Spell Descriptions" in found

    spells = _load("srd51_spells.json")["spells"]
    fireball = spells["fireball"]
    assert fireball["level"] == 3
    assert fireball["school"] == "evocation"
    assert fireball["casting_time"] == "1 action"
    assert "explosion of flame" in fireball["description"]
    assert len(spells) >= 300
    assert spells["detect magic"]["school"] == "divination"
    assert spells["detect magic"]["level"] == 1
    assert "Alarm" not in spells["aid"]["description"]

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
    assert conditions["extractor"] == "scripts/extract_srd51_conditions.py"
    assert "alarm" in spells
    assert "Alarm" not in spells["aid"]["description"]

    for filename, minimum in (
        ("srd51_character_creation.json", 4),
        ("srd51_feats.json", 1),
        ("srd51_ability_scores.json", 6),
        ("srd51_adventuring.json", 4),
        ("srd51_spellcasting.json", 4),
        ("srd51_spell_lists.json", 8),
        ("srd51_traps.json", 1),
        ("srd51_diseases.json", 1),
        ("srd51_madness.json", 1),
        ("srd51_objects.json", 1),
        ("srd51_poisons.json", 1),
        ("srd51_pantheons.json", 1),
        ("srd51_planes.json", 1),
        ("srd51_sentient_items.json", 1),
    ):
        payload = _load(filename)
        assert payload["entry_count"] >= minimum
        assert payload["source_pdf"] == "SRD_CC_v5.1.pdf"
        assert payload["entries"]
