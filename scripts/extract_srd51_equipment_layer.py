"""SRD layer 2 — equipment records (pin + PDF bible merge) + engine / Ch1 hooks.

Regenerate artifact and pytest kotva:

    PYTHONPATH=. python scripts/extract_srd51_equipment_layer.py

Output:
- ``data/srd/srd51_equipment_hooks.json``
- ``tests/test_srd_equipment_layer.py`` (generated constants — do not hand-edit counts)
"""

from __future__ import annotations

import json
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
OUT_PATH = REPO / "data" / "srd" / "srd51_equipment_hooks.json"
TEST_PATH = REPO / "tests" / "test_srd_equipment_layer.py"
PDF_EXTRACT_PATH = REPO / "data" / "srd" / "srd51_equipment.json"
CHAPTER_ONE_HOOKS_PATH = REPO / "data" / "srd" / "srd51_chapter_one_hooks.json"

ENGINE_WEAPON_TO_PIN: dict[str, str] = {
    "light_crossbow": "crossbow-light",
    "heavy_crossbow": "crossbow-heavy",
    "hand_crossbow": "crossbow-hand",
}

ENGINE_ARMOR_TO_PIN: dict[str, str] = {
    "leather_armor": "leather-armor",
    "studded_leather": "studded-leather-armor",
    "scale_mail": "scale-mail",
    "chain_mail": "chain-mail",
    "shield": "shield",
}

_PDF_NAME_ALIASES: dict[str, str] = {
    "crossbow, light": "crossbow-light",
    "crossbow, heavy": "crossbow-heavy",
    "crossbow, hand": "crossbow-hand",
}


def _prop_indexes(row: dict) -> list[str]:
    props = row.get("properties")
    if not isinstance(props, list):
        return []
    out: list[str] = []
    for item in props:
        if isinstance(item, dict) and item.get("index"):
            out.append(str(item["index"]).casefold())
    return sorted(out)


def _pin_desc(row: dict) -> str:
    # Equipment pin rows are structured; no long desc field on gear weapons.
    return str(row.get("name") or "")


def _pdf_name_to_pin_index(name: str, pin_by_name: dict[str, str]) -> str | None:
    key = name.strip().casefold()
    alias = _PDF_NAME_ALIASES.get(key)
    if alias:
        return alias
    if key in pin_by_name:
        return pin_by_name[key]
    hyphen = key.replace(" ", "-")
    if hyphen in pin_by_name:
        return pin_by_name[hyphen]
    return None


def _build_pdf_by_pin(pdf_block: dict, pin_by_name: dict[str, str]) -> dict[str, dict]:
    pdf_by_pin: dict[str, dict] = {}
    for section in ("weapons", "armor"):
        for row in pdf_block.get(section) or []:
            if not isinstance(row, dict) or not row.get("name"):
                continue
            pin_index = _pdf_name_to_pin_index(str(row["name"]), pin_by_name)
            if pin_index:
                pdf_by_pin[pin_index] = {**row, "pdf_section": section}
    for row in pdf_block.get("adventuring_gear") or []:
        if not isinstance(row, dict) or not row.get("name"):
            continue
        pin_index = _pdf_name_to_pin_index(str(row["name"]), pin_by_name)
        if pin_index:
            pdf_by_pin[pin_index] = {**row, "pdf_section": "adventuring_gear"}
    return pdf_by_pin


def _armor_category_from_pin(pin_index: str, row: dict) -> str:
    if "shield" in pin_index:
        return "shield"
    armor_cat = str(row.get("armor_category") or "").casefold()
    if not armor_cat and isinstance(row.get("equipment_category"), dict):
        armor_cat = str(row["equipment_category"].get("index") or "").casefold()
    if "heavy" in armor_cat:
        return "heavy"
    if "medium" in armor_cat:
        return "medium"
    if row.get("armor_class"):
        return "light"
    return "gear"


def _record_from_pin(row: dict, pdf_row: dict | None) -> dict:
    pin_index = str(row.get("index") or "")
    damage = row.get("damage")
    is_weapon = isinstance(damage, dict) and damage.get("damage_dice")
    ac = row.get("armor_class")
    is_armor = isinstance(ac, dict) and ac.get("base") is not None

    rec: dict = {
        "index": pin_index,
        "pin_name": str(row.get("name") or pin_index),
        "pin_url": row.get("url"),
    }

    if is_weapon:
        dtype = damage.get("damage_type")
        damage_type = "bludgeoning"
        if isinstance(dtype, dict) and dtype.get("index"):
            damage_type = str(dtype["index"]).casefold()
        weapon_cat = str(row.get("weapon_category") or "").casefold()
        normal = 5
        long = 5
        rng = row.get("range")
        if isinstance(rng, dict):
            if rng.get("normal") is not None:
                normal = int(rng["normal"])
            if rng.get("long") is not None:
                long = int(rng["long"])
        rec.update(
            {
                "kind": "weapon",
                "damage_dice": str(damage.get("damage_dice") or "").strip().lower(),
                "damage_type": damage_type,
                "weapon_category": weapon_cat,
                "weapon_range": str(row.get("weapon_range") or "Melee"),
                "properties": _prop_indexes(row),
                "normal_range_ft": normal,
                "long_range_ft": long,
            }
        )
    elif is_armor:
        base = int(ac["base"])
        max_dex = ac.get("max_bonus")
        rec.update(
            {
                "kind": "armor",
                "armor_category": _armor_category_from_pin(pin_index, row),
                "base_ac": base,
                "dex_bonus": bool(ac.get("dex_bonus")),
                "max_dex_bonus": int(max_dex) if max_dex is not None else None,
                "strength_requirement": int(row.get("str_minimum") or 0),
                "stealth_disadvantage": bool(row.get("stealth_disadvantage")),
            }
        )
    else:
        cat = row.get("equipment_category")
        cat_index = ""
        if isinstance(cat, dict):
            cat_index = str(cat.get("index") or "")
        rec["kind"] = "gear"
        rec["equipment_category_index"] = cat_index

    if pdf_row:
        rec["pdf_page"] = pdf_row.get("pdf_page")
        if pdf_row.get("cost"):
            rec["pdf_cost"] = pdf_row["cost"]
        if pdf_row.get("weight"):
            rec["pdf_weight"] = pdf_row["weight"]
        if pdf_row.get("pdf_section"):
            rec["pdf_section"] = pdf_row["pdf_section"]

    return rec


def build_artifact() -> dict:
    from app.engine.srd_catalog import PIN_SHA, pinned_rows

    pdf_root = json.loads(PDF_EXTRACT_PATH.read_text(encoding="utf-8"))
    pdf_block = pdf_root["equipment"]
    pin_rows = list(pinned_rows("equipment"))
    pin_by_name = {str(r.get("name") or "").casefold(): str(r.get("index") or "") for r in pin_rows}
    pdf_by_pin = _build_pdf_by_pin(pdf_block, pin_by_name)

    records: dict[str, dict] = {}
    for row in sorted(pin_rows, key=lambda r: str(r.get("index") or "")):
        pin_index = str(row.get("index") or "")
        if not pin_index:
            continue
        records[pin_index] = _record_from_pin(row, pdf_by_pin.get(pin_index))

    weapon_count = sum(1 for r in records.values() if r.get("kind") == "weapon")
    armor_count = sum(1 for r in records.values() if r.get("kind") == "armor")

    ch1 = json.loads(CHAPTER_ONE_HOOKS_PATH.read_text(encoding="utf-8"))
    potion = ch1.get("healing_potion") or {}
    chapter_hooks = {
        str(potion.get("item_key") or "healing_potion"): str(potion.get("pin_equipment_index") or "")
    }

    for engine_key, pin_index in {**ENGINE_WEAPON_TO_PIN}.items():
        if pin_index not in records:
            raise RuntimeError(f"engine weapon {engine_key!r} pin {pin_index!r} missing from pin")
    for engine_key, pin_index in ENGINE_ARMOR_TO_PIN.items():
        if pin_index not in records:
            raise RuntimeError(f"engine armor {engine_key!r} pin {pin_index!r} missing from pin")
    return {
        "schema": "srd_equipment_layer_v1",
        "source_pdf_extract": "data/srd/srd51_equipment.json",
        "source_pin": "data/srd/5e-bits-2014/5e-SRD-Equipment.json",
        "pin_git_sha": PIN_SHA,
        "extractor": "scripts/extract_srd51_equipment_layer.py",
        "pin_equipment_count": len(records),
        "pin_weapon_count": weapon_count,
        "pin_armor_count": armor_count,
        "pdf_matched_count": len(pdf_by_pin),
        "engine_weapon_to_pin": dict(sorted(ENGINE_WEAPON_TO_PIN.items())),
        "engine_armor_to_pin": dict(sorted(ENGINE_ARMOR_TO_PIN.items())),
        "chapter_one_equipment_hooks": dict(sorted(chapter_hooks.items())),
        "equipment": records,
    }


def _render_test(artifact: dict) -> str:
    from app.engine.equipment import ARMORS, WEAPONS

    count = artifact["pin_equipment_count"]
    weapons = artifact["pin_weapon_count"]
    armors = artifact["pin_armor_count"]
    pdf_matched = artifact["pdf_matched_count"]
    engine_weapons = sorted(k for k in WEAPONS if k != "unarmed")
    engine_armors = sorted(k for k in ARMORS if k != "shield")
    engine_armors.append("shield")
    ew_repr = ",\n        ".join(f'"{k}"' for k in engine_weapons)
    ea_repr = ",\n        ".join(f'"{k}"' for k in engine_armors)
    return f'''"""CI kotva: SRD layer 2 equipment (GENERATED).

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

_EXPECTED_PIN_EQUIPMENT_COUNT = {count}
_EXPECTED_PIN_WEAPON_COUNT = {weapons}
_EXPECTED_PIN_ARMOR_COUNT = {armors}
_EXPECTED_PDF_MATCHED_COUNT = {pdf_matched}
_ENGINE_WEAPON_KEYS = (
        {ew_repr}
)
_ENGINE_ARMOR_KEYS = (
        {ea_repr}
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
'''


def main() -> None:
    artifact = build_artifact()
    OUT_PATH.write_text(json.dumps(artifact, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    TEST_PATH.write_text(_render_test(artifact), encoding="utf-8")
    print(
        f"wrote {OUT_PATH} ({artifact['pin_equipment_count']} items, "
        f"{artifact['pin_weapon_count']} weapons, {artifact['pdf_matched_count']} pdf merges)"
    )
    print(f"wrote {TEST_PATH}")


if __name__ == "__main__":
    main()