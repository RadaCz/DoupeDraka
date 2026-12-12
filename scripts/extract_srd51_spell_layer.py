"""SRD layer 2 — Chapter One spell pin batch (tranche 10 slice 1).

Vertical journey batch only — not bulk 319 spells.

Regenerate artifact and pytest kotva:

    PYTHONPATH=. python scripts/extract_srd51_spell_layer.py

Output:
- ``data/srd/srd51_spell_hooks.json``
- ``tests/test_srd_spell_layer.py`` (generated constants — do not hand-edit counts)
"""

from __future__ import annotations

import json
import re
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
OUT_PATH = REPO / "data" / "srd" / "srd51_spell_hooks.json"
TEST_PATH = REPO / "tests" / "test_srd_spell_layer.py"
SPELLS_JSON = REPO / "data" / "srd" / "srd51_spells.json"

JOURNEY_HOOK_P1_SPINE = "chapter_one_spine"
JOURNEY_HOOK_P2_SCENE = "chapter_one_scene"


def _slug(name: str) -> str:
    return re.sub(r"\s+", " ", name.strip()).casefold()


def _concentration_from_pin(row: dict) -> bool:
    duration = str(row.get("duration") or "").casefold()
    if duration.startswith("concentration"):
        return True
    desc = str(row.get("description") or "").casefold()
    return "concentration" in desc and "up to" in desc


def build_artifact() -> dict:
    from app.engine.chapter_one_srd_data import (
        CHAPTER_ONE_P1_MODELED_SPELL_KEYS,
        CHAPTER_ONE_P2_SCENE_MODELED_SPELL_KEYS,
        CHAPTER_ONE_PLAYER_FACING_MODELED_SPELL_KEYS,
    )
    from app.engine.spells import MODELED_SPELL_EFFECTS

    spells_src = json.loads(SPELLS_JSON.read_text(encoding="utf-8"))
    pin_spells = spells_src.get("spells") or {}
    if not isinstance(pin_spells, dict):
        raise RuntimeError("srd51_spells.json missing spells dict")

    ordered_names = sorted(CHAPTER_ONE_PLAYER_FACING_MODELED_SPELL_KEYS, key=lambda n: n.casefold())
    missing_pin: list[str] = []
    missing_modeled: list[str] = []
    records: dict[str, dict] = {}

    for engine_name in ordered_names:
        slug = _slug(engine_name)
        pin_row = pin_spells.get(slug)
        if pin_row is None:
            missing_pin.append(engine_name)
            continue
        if engine_name not in MODELED_SPELL_EFFECTS:
            missing_modeled.append(engine_name)
        tier = (
            JOURNEY_HOOK_P1_SPINE
            if engine_name in CHAPTER_ONE_P1_MODELED_SPELL_KEYS
            else JOURNEY_HOOK_P2_SCENE
        )
        records[slug] = {
            "pin_slug": slug,
            "engine_spell_name": engine_name,
            "pin_name": str(pin_row.get("name") or engine_name),
            "level": pin_row.get("level"),
            "school": str(pin_row.get("school") or ""),
            "casting_time": str(pin_row.get("casting_time") or ""),
            "range": str(pin_row.get("range") or ""),
            "duration": str(pin_row.get("duration") or ""),
            "concentration": _concentration_from_pin(pin_row),
            "pdf_page": pin_row.get("pdf_page"),
            "desc_preview": str(pin_row.get("description") or "")[:280],
            "journey_tier": tier,
            "journey_hook": tier,
            "effect_modeled": engine_name in MODELED_SPELL_EFFECTS,
            "resolver": "spells",
        }

    if missing_pin:
        raise RuntimeError(f"Chapter One spells missing from srd51_spells.json pin: {missing_pin}")
    if missing_modeled:
        raise RuntimeError(f"Chapter One spells missing from MODELED_SPELL_EFFECTS: {missing_modeled}")

    p1_count = sum(1 for r in records.values() if r["journey_tier"] == JOURNEY_HOOK_P1_SPINE)
    p2_count = sum(1 for r in records.values() if r["journey_tier"] == JOURNEY_HOOK_P2_SCENE)

    return {
        "schema": "srd_spell_layer_v1",
        "source_extract": "data/srd/srd51_spells.json",
        "extractor": "scripts/extract_srd51_spell_layer.py",
        "chapter_one_batch": "player_facing_modeled_v1",
        "chapter_one_spell_count": len(records),
        "chapter_one_p1_spine_count": p1_count,
        "chapter_one_p2_scene_count": p2_count,
        "spells": dict(sorted(records.items())),
    }


def _render_test(artifact: dict) -> str:
    total = artifact["chapter_one_spell_count"]
    p1 = artifact["chapter_one_p1_spine_count"]
    p2 = artifact["chapter_one_p2_scene_count"]
    return f'''"""CI kotva: SRD layer 10 spells — Ch1 vertical batch (GENERATED).

Regenerate — do not hand-edit counts:

    PYTHONPATH=. python scripts/extract_srd51_spell_layer.py
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from app.engine import srd_spell_layer_facts
from app.engine.chapter_one_srd_data import (
    CHAPTER_ONE_P1_MODELED_SPELL_KEYS,
    CHAPTER_ONE_P2_SCENE_MODELED_SPELL_KEYS,
    CHAPTER_ONE_PLAYER_FACING_MODELED_SPELL_KEYS,
)

pytestmark = pytest.mark.regress

REPO = Path(__file__).resolve().parents[1]
ARTIFACT_PATH = REPO / "data" / "srd" / "srd51_spell_hooks.json"

_EXPECTED_SPELL_COUNT = {total}
_EXPECTED_P1_COUNT = {p1}
_EXPECTED_P2_COUNT = {p2}


def test_spell_layer_artifact_schema():
    data = json.loads(ARTIFACT_PATH.read_text(encoding="utf-8"))
    assert data["schema"] == "srd_spell_layer_v1"
    assert data["chapter_one_spell_count"] == _EXPECTED_SPELL_COUNT
    assert data["chapter_one_p1_spine_count"] == _EXPECTED_P1_COUNT
    assert data["chapter_one_p2_scene_count"] == _EXPECTED_P2_COUNT
    assert len(data["spells"]) == _EXPECTED_SPELL_COUNT
    assert ARTIFACT_PATH.stat().st_size > 1500


def test_spell_layer_facts_counts_match_artifact():
    assert srd_spell_layer_facts.chapter_one_spell_count() == _EXPECTED_SPELL_COUNT
    assert srd_spell_layer_facts.chapter_one_p1_spine_count() == _EXPECTED_P1_COUNT
    assert srd_spell_layer_facts.chapter_one_p2_scene_count() == _EXPECTED_P2_COUNT


def test_chapter_one_player_facing_spells_all_modeled_in_layer():
    for name in CHAPTER_ONE_PLAYER_FACING_MODELED_SPELL_KEYS:
        rec = srd_spell_layer_facts.spell_layer_record(name)
        assert rec.effect_modeled is True
        assert rec.engine_spell_name == name


def test_p1_and_p2_tiers_partition_player_facing_spells():
    p1 = srd_spell_layer_facts.spells_for_journey_hook("chapter_one_spine")
    p2 = srd_spell_layer_facts.spells_for_journey_hook("chapter_one_scene")
    assert frozenset(r.engine_spell_name for r in p1) == CHAPTER_ONE_P1_MODELED_SPELL_KEYS
    assert frozenset(r.engine_spell_name for r in p2) == CHAPTER_ONE_P2_SCENE_MODELED_SPELL_KEYS


def test_fire_bolt_pin_metadata_sample():
    rec = srd_spell_layer_facts.spell_layer_record("Fire Bolt")
    assert rec.level == 0
    assert rec.school == "evocation"
    assert rec.journey_hook == "chapter_one_spine"
'''


def main() -> None:
    artifact = build_artifact()
    OUT_PATH.write_text(json.dumps(artifact, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    TEST_PATH.write_text(_render_test(artifact), encoding="utf-8")
    print(
        f"wrote {OUT_PATH} ({artifact['chapter_one_spell_count']} Ch1 spells, "
        f"p1={artifact['chapter_one_p1_spine_count']} p2={artifact['chapter_one_p2_scene_count']})"
    )
    print(f"wrote {TEST_PATH}")


if __name__ == "__main__":
    main()