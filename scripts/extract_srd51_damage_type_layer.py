"""SRD layer 2 — damage type records + Chapter One spell damage hooks.

Regenerate artifact and pytest kotva:

    PYTHONPATH=. python scripts/extract_srd51_damage_type_layer.py

Output:
- ``data/srd/srd51_damage_type_hooks.json``
- ``tests/test_srd_damage_type_layer.py`` (generated constants — do not hand-edit counts)
"""

from __future__ import annotations

import json
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
OUT_PATH = REPO / "data" / "srd" / "srd51_damage_type_hooks.json"
TEST_PATH = REPO / "tests" / "test_srd_damage_type_layer.py"

# Modeled spells that apply typed damage on save / hit paths (engine hook catalog).
# Regenerate artifact after changing this map — consumers read the JSON via srd_damage_facts.
MODELED_SPELL_DAMAGE_TYPES: dict[str, str] = {
    "Sacred Flame": "radiant",
    "Guiding Bolt": "radiant",
    "Inflict Wounds": "necrotic",
    "Fire Bolt": "fire",
    "Burning Hands": "fire",
    "Fireball": "fire",
    "Scorching Ray": "fire",
    "Vicious Mockery": "psychic",
    "Thunderwave": "thunder",
    "Call Lightning": "lightning",
    "Lightning Bolt": "lightning",
    "Acid Splash": "acid",
    "Poison Spray": "poison",
    "Chill Touch": "necrotic",
    "Ray of Frost": "cold",
    "Shocking Grasp": "lightning",
    "Eldritch Blast": "force",
    "Magic Missile": "force",
}


def _pin_desc(row: dict) -> str:
    desc = row.get("desc")
    if isinstance(desc, list):
        return " ".join(str(part) for part in desc).strip()
    if isinstance(desc, str):
        return desc.strip()
    return ""


def build_artifact() -> dict:
    from app.engine.srd_catalog import PIN_SHA, pinned_rows

    extract_path = REPO / "data" / "srd" / "srd51_conditions_damage.json"
    extract_block = json.loads(extract_path.read_text(encoding="utf-8"))["damage_types"]
    pin_by_index = {str(row.get("index") or ""): row for row in pinned_rows("damage_types")}

    if set(extract_block) != set(pin_by_index):
        missing_extract = sorted(set(pin_by_index) - set(extract_block))
        missing_pin = sorted(set(extract_block) - set(pin_by_index))
        raise RuntimeError(
            f"damage_type id mismatch: missing_extract={missing_extract} missing_pin={missing_pin}"
        )

    records: dict[str, dict] = {}
    for dtype_id in sorted(extract_block):
        pdf_row = extract_block[dtype_id]
        pin_row = pin_by_index[dtype_id]
        records[dtype_id] = {
            "index": dtype_id,
            "name": pdf_row["name"],
            "definition": pdf_row["definition"],
            "pdf_page": pdf_row.get("pdf_page"),
            "pin_name": pin_row.get("name"),
            "pin_desc": _pin_desc(pin_row),
            "pin_url": pin_row.get("url"),
        }

    for dtype_id, row in records.items():
        if row["name"].casefold() != dtype_id:
            raise RuntimeError(f"damage type name/id mismatch for {dtype_id!r}")
        if not row["definition"].strip():
            raise RuntimeError(f"empty PDF definition for {dtype_id}")

    return {
        "schema": "srd_damage_type_layer_v1",
        "source_pdf_extract": "data/srd/srd51_conditions_damage.json",
        "source_pin": "data/srd/5e-bits-2014/5e-SRD-Damage-Types.json",
        "pin_git_sha": PIN_SHA,
        "extractor": "scripts/extract_srd51_damage_type_layer.py",
        "damage_type_count": len(records),
        "damage_types": records,
        "modeled_spell_damage_types": dict(sorted(MODELED_SPELL_DAMAGE_TYPES.items())),
    }


def _render_test(artifact: dict) -> str:
    count = artifact["damage_type_count"]
    ids = sorted(artifact["damage_types"])
    ids_repr = ",\n        ".join(f'"{i}"' for i in ids)
    spell_count = len(artifact["modeled_spell_damage_types"])
    return f'''"""CI kotva: SRD layer 2 damage types (GENERATED).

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

# Generated from artifact at extract time ({count} types, {spell_count} spell hooks).
_EXPECTED_DAMAGE_TYPE_COUNT = {count}
_EXPECTED_DAMAGE_TYPE_IDS = (
        {ids_repr}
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
    hooks = {{
        spell: dtype
        for spell, dtype in srd_damage_facts.modeled_spell_damage_types().items()
        if spell in CHAPTER_ONE_PLAYER_FACING_MODELED_SPELL_KEYS
    }}
    assert hooks
    for spell, dtype in hooks.items():
        assert spell in CHAPTER_ONE_PLAYER_FACING_MODELED_SPELL_KEYS
        assert dtype in _EXPECTED_DAMAGE_TYPE_IDS


def test_unknown_damage_type_fails_closed():
    with pytest.raises(srd_damage_facts.UnknownDamageTypeError):
        srd_damage_facts.require_damage_type_id("void")
'''


def main() -> None:
    artifact = build_artifact()
    OUT_PATH.write_text(json.dumps(artifact, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    TEST_PATH.write_text(_render_test(artifact), encoding="utf-8")
    print(
        f"wrote {OUT_PATH} ({artifact['damage_type_count']} types, "
        f"{len(artifact['modeled_spell_damage_types'])} spell hooks)"
    )
    print(f"wrote {TEST_PATH}")


if __name__ == "__main__":
    main()