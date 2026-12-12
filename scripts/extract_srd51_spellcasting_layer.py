"""SRD layer 2 — spellcasting pin records + Chapter One cast pipeline hooks.

Regenerate artifact and pytest kotva:

    PYTHONPATH=. python scripts/extract_srd51_spellcasting_layer.py

Output:
- ``data/srd/srd51_spellcasting_hooks.json``
- ``tests/test_srd_spellcasting_layer.py`` (generated constants — do not hand-edit counts)
"""

from __future__ import annotations

import json
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
OUT_PATH = REPO / "data" / "srd" / "srd51_spellcasting_hooks.json"
TEST_PATH = REPO / "tests" / "test_srd_spellcasting_layer.py"
SPELLCASTING_JSON = REPO / "data" / "srd" / "srd51_spellcasting.json"
CHAPTER_ONE_HOOKS_PATH = REPO / "data" / "srd" / "srd51_chapter_one_hooks.json"

# Core SRD spellcasting rules (PDF pins — metadata for cast pipeline honesty).
PINNED_RULE_KEYS: tuple[str, ...] = (
    "spell slots",
    "known and prepared spells",
    "cantrips",
    "casting a spell",
    "rituals",
    "casting in armor",
    "spell level",
    "what is a spell?",
    "concentration",
)

# ``concentration`` is embedded in casting a spell body — synthetic pin for loader/tests.
SYNTHETIC_CONCENTRATION_PIN = True

ENGINE_MODELED_CAST_PIPELINE: dict[str, dict] = {
    "spend_spell_slot": {
        "srd_rule_keys": ("spell slots",),
        "resolver": "service_spellcasting",
        "notes": "Expends slot on cast; long rest restores per SRD pin",
    },
    "prepared_known_gate": {
        "srd_rule_keys": ("known and prepared spells",),
        "resolver": "service_spellcasting",
        "notes": "Reject cast when spell not in known+prepared",
    },
    "cantrip_no_slot": {
        "srd_rule_keys": ("cantrips",),
        "resolver": "spells",
        "notes": "Level-0 spells do not consume spell slots",
    },
    "concentration_start": {
        "srd_rule_keys": ("casting a spell", "concentration"),
        "resolver": "concentration.start_concentration",
        "notes": "Single active concentration; replaces prior",
    },
    "concentration_damage_save": {
        "srd_rule_keys": ("casting a spell", "concentration"),
        "resolver": "concentration.concentration_save_after_damage",
        "dc_formula": "max(10, damage // 2)",
        "save_ability": "constitution",
    },
    "armor_proficiency_gate": {
        "srd_rule_keys": ("casting in armor",),
        "resolver": "service_spellcasting",
        "notes": "Armor proficiency required to cast (SRD pin)",
    },
}

CHAPTER_ONE_MVP_SPELLCASTER_CLASSES: tuple[str, ...] = ("cleric", "wizard")


def _body_preview(row: dict, limit: int = 280) -> str:
    return str(row.get("body") or "").strip()[:limit]


def _concentration_excerpt(body: str, limit: int = 320) -> str:
    marker = "Concentration "
    idx = body.find(marker)
    if idx < 0:
        return body[:limit]
    return body[idx : idx + limit]


def build_artifact() -> dict:
    from app.engine.concentration import CONCENTRATION_SPELLS
    from app.engine.srd_catalog import PIN_SHA

    src = json.loads(SPELLCASTING_JSON.read_text(encoding="utf-8"))
    entries = src.get("entries") or {}
    if not isinstance(entries, dict):
        raise RuntimeError("srd51_spellcasting.json missing entries dict")

    missing = [k for k in PINNED_RULE_KEYS if k != "concentration" and k not in entries]
    if missing:
        raise RuntimeError(f"pinned spellcasting rules missing from extract: {missing}")

    ch1 = json.loads(CHAPTER_ONE_HOOKS_PATH.read_text(encoding="utf-8"))
    mvp_classes = ch1.get("mvp_classes") or []
    if not isinstance(mvp_classes, list):
        raise RuntimeError("chapter_one_hooks mvp_classes invalid")
    for cls in CHAPTER_ONE_MVP_SPELLCASTER_CLASSES:
        if cls not in {str(c).casefold() for c in mvp_classes}:
            raise RuntimeError(f"chapter one MVP missing spellcaster class {cls!r}")

    rules: dict[str, dict] = {}
    for key in PINNED_RULE_KEYS:
        if key == "concentration":
            casting = entries["casting a spell"]
            body = str(casting.get("body") or "")
            rules[key] = {
                "key": key,
                "name": "Concentration",
                "pdf_page": casting.get("pdf_page"),
                "desc_preview": _concentration_excerpt(body),
                "synthetic_from": "casting a spell",
            }
            continue
        row = entries[key]
        rules[key] = {
            "key": key,
            "name": str(row.get("name") or key),
            "pdf_page": row.get("pdf_page"),
            "desc_preview": _body_preview(row),
        }

    chapter_one = {
        "mvp_spellcaster_classes": list(CHAPTER_ONE_MVP_SPELLCASTER_CLASSES),
        "concentration_spell_names": sorted(CONCENTRATION_SPELLS),
        "concentration_save_ability": "constitution",
        "concentration_damage_dc_formula": "max(10, damage // 2)",
    }

    return {
        "schema": "srd_spellcasting_layer_v1",
        "source_extract": "data/srd/srd51_spellcasting.json",
        "pin_git_sha": PIN_SHA,
        "extractor": "scripts/extract_srd51_spellcasting_layer.py",
        "pinned_rule_count": len(rules),
        "engine_modeled_pipeline_count": len(ENGINE_MODELED_CAST_PIPELINE),
        "engine_modeled_cast_pipeline": ENGINE_MODELED_CAST_PIPELINE,
        "chapter_one_spellcasting": chapter_one,
        "rules": dict(sorted(rules.items())),
    }


def _render_test(artifact: dict) -> str:
    rule_count = artifact["pinned_rule_count"]
    pipeline_count = artifact["engine_modeled_pipeline_count"]
    return f'''"""CI kotva: SRD layer 2 spellcasting — PDF rules + cast pipeline hooks (GENERATED).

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

_EXPECTED_PINNED_RULE_COUNT = {rule_count}
_EXPECTED_PIPELINE_COUNT = {pipeline_count}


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
'''


def main() -> None:
    artifact = build_artifact()
    OUT_PATH.write_text(json.dumps(artifact, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    TEST_PATH.write_text(_render_test(artifact), encoding="utf-8")
    print(
        f"wrote {OUT_PATH} ({artifact['pinned_rule_count']} rules, "
        f"{artifact['engine_modeled_pipeline_count']} pipeline hooks)"
    )
    print(f"wrote {TEST_PATH}")


if __name__ == "__main__":
    main()