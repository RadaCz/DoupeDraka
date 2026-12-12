"""The 2014 5e-bits dump is the checked-in rules source for the eight pin domains."""

from __future__ import annotations

import json

from app.engine.srd_catalog import PIN_DIR, PIN_FILES, PIN_SHA, pin_source, pinned_rows


def test_pin_records_the_upstream_sha_and_cc_by():
    source = pin_source()
    assert source["git_sha"] == PIN_SHA
    assert source["api"] == "/api/2014"
    assert source["excluded_api"] == "/api/2024"
    assert "CC-BY-4.0" in source["attribution"]
    assert "Wizards of the Coast" in source["attribution"]
    on_disk = json.loads((PIN_DIR / "SOURCE.json").read_text(encoding="utf-8"))
    assert on_disk["path"] == "packages/5e-database/src/2014/en"
    for filename in PIN_FILES.values():
        assert (PIN_DIR / filename).is_file()


def test_pin_covers_the_eight_domains():
    spells = pinned_rows("spells")
    aid = next(row for row in spells if row["index"] == "aid")
    detect = next(row for row in spells if row["index"] == "detect-magic")
    assert aid["level"] == 2
    assert aid["school"]["url"].startswith("/api/2014/")
    assert detect["concentration"] is True
    assert len(spells) >= 300

    conditions = pinned_rows("conditions")
    assert any(row["index"] == "blinded" for row in conditions)
    assert len(conditions) >= 14
    assert any(row["index"] == "fire" for row in pinned_rows("damage_types"))

    equipment = pinned_rows("equipment")
    longsword = next(row for row in equipment if row["index"] == "longsword")
    assert longsword["damage"]["damage_dice"] == "1d8"
    assert longsword["url"].startswith("/api/2014/")

    assert any(row["index"] == "dwarf" for row in pinned_rows("races"))
    wizard = next(row for row in pinned_rows("classes") if row["index"] == "wizard")
    assert wizard["hit_die"] == 6
    goblin = next(row for row in pinned_rows("monsters") if row["index"] == "goblin")
    assert goblin["armor_class"][0]["value"] == 15
    bag = next(row for row in pinned_rows("magic_items") if row["index"] == "bag-of-holding")
    assert bag["rarity"]["name"] == "Uncommon"
    assert "/api/2024/" not in bag["url"]
    stealth = next(row for row in pinned_rows("skills") if row["index"] == "stealth")
    assert stealth["ability_score"]["index"] == "dex"
    assert len(pinned_rows("skills")) == 18
