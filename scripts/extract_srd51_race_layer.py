"""SRD layer 2 — race pin records + Chapter One MVP trait hooks (not bulk 9-race mechanics).

Regenerate artifact and pytest kotva:

    PYTHONPATH=. python scripts/extract_srd51_race_layer.py

Output:
- ``data/srd/srd51_race_hooks.json``
- ``tests/test_srd_race_layer.py`` (generated constants — do not hand-edit counts)
"""

from __future__ import annotations

import json
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
OUT_PATH = REPO / "data" / "srd" / "srd51_race_hooks.json"
TEST_PATH = REPO / "tests" / "test_srd_race_layer.py"
CHAPTER_ONE_HOOKS_PATH = REPO / "data" / "srd" / "srd51_chapter_one_hooks.json"

_PIN_ABILITY_TO_ENGINE: dict[str, str] = {
    "str": "strength",
    "dex": "dexterity",
    "con": "constitution",
    "int": "intelligence",
    "wis": "wisdom",
    "cha": "charisma",
}

# Chapter One P1 trait entity slots wired in race_features (metadata only).
ENGINE_MVP_RACE_TRAIT_HOOKS: dict[str, tuple[str, ...]] = {
    "human": ("versatile",),
    "elf": ("darkvision", "keen_senses", "fey_ancestry", "trance"),
    "dwarf": ("darkvision", "dwarven_resilience", "stonecunning", "dwarven_combat_training"),
    "halfling": ("lucky", "brave", "halfling_nimbleness"),
}


def _engine_ability(pin_index: str, engine_abilities: frozenset[str]) -> str | None:
    key = str(pin_index or "").strip().casefold()
    if key in engine_abilities:
        return key
    mapped = _PIN_ABILITY_TO_ENGINE.get(key)
    if mapped in engine_abilities:
        return mapped
    return None


def _ability_bonuses(row: dict, engine_abilities: frozenset[str]) -> list[dict]:
    bonuses = row.get("ability_bonuses")
    if not isinstance(bonuses, list):
        return []
    out: list[dict] = []
    for item in bonuses:
        if not isinstance(item, dict):
            continue
        ab = item.get("ability_score")
        bonus = item.get("bonus")
        if isinstance(ab, dict) and ab.get("index") is not None and bonus is not None:
            name = _engine_ability(str(ab["index"]), engine_abilities)
            if name:
                out.append({"ability": name, "bonus": int(bonus)})
    return out


def _subrace_indexes(row: dict) -> list[str]:
    subs = row.get("subraces")
    if not isinstance(subs, list):
        return []
    return sorted(str(item["index"]) for item in subs if isinstance(item, dict) and item.get("index"))


def _pin_trait_indexes(row: dict) -> list[str]:
    traits = row.get("traits")
    if not isinstance(traits, list):
        return []
    return sorted(str(item["index"]) for item in traits if isinstance(item, dict) and item.get("index"))


def _speed_ft(row: dict) -> int:
    speed = row.get("speed")
    if isinstance(speed, int):
        return speed
    if isinstance(speed, str) and speed.strip().isdigit():
        return int(speed.strip())
    return 30


def _record_from_pin(row: dict, *, mvp_keys: frozenset[str], engine_abilities: frozenset[str]) -> dict:
    pin_index = str(row.get("index") or "")
    classification = "mvp_playable" if pin_index in mvp_keys else "reference_only"
    hooks: list[str] = []
    if classification == "mvp_playable":
        hooks = list(ENGINE_MVP_RACE_TRAIT_HOOKS.get(pin_index, ()))
    return {
        "index": pin_index,
        "pin_name": str(row.get("name") or pin_index),
        "pin_url": row.get("url"),
        "speed_ft": _speed_ft(row),
        "size": str(row.get("size") or "Medium"),
        "ability_bonuses": _ability_bonuses(row, engine_abilities),
        "pin_trait_indexes": _pin_trait_indexes(row),
        "subrace_indexes": _subrace_indexes(row),
        "classification": classification,
        "engine_trait_hooks": hooks,
    }


def build_artifact() -> dict:
    from app.engine.catalog import ABILITY_ORDER
    from app.engine.ruleset_v1 import MVP_RACES
    from app.engine.srd_catalog import PIN_SHA, pinned_rows

    engine_abilities = frozenset(ABILITY_ORDER)
    mvp_keys = frozenset(MVP_RACES)
    ch1 = json.loads(CHAPTER_ONE_HOOKS_PATH.read_text(encoding="utf-8"))
    ch1_mvp = frozenset(str(k).casefold() for k in (ch1.get("mvp_races") or []))
    if ch1_mvp != mvp_keys:
        raise RuntimeError(f"chapter_one_hooks mvp_races {sorted(ch1_mvp)!r} != MVP_RACES {sorted(mvp_keys)!r}")

    races: dict[str, dict] = {}
    mvp_count = 0
    reference_count = 0
    for row in pinned_rows("races"):
        pin_index = str(row.get("index") or "")
        if not pin_index:
            continue
        rec = _record_from_pin(row, mvp_keys=mvp_keys, engine_abilities=engine_abilities)
        races[pin_index] = rec
        if rec["classification"] == "mvp_playable":
            mvp_count += 1
        else:
            reference_count += 1

    pin_catalog_count = len(races)
    if pin_catalog_count != 9:
        raise RuntimeError(f"expected 9 SRD races in pin, got {pin_catalog_count}")
    if mvp_count != 4:
        raise RuntimeError(f"expected 4 MVP races, got {mvp_count}")

    for mvp in sorted(mvp_keys):
        if mvp not in races:
            raise RuntimeError(f"MVP race {mvp!r} missing from pin extract")
        expected_hooks = ENGINE_MVP_RACE_TRAIT_HOOKS.get(mvp, ())
        if list(races[mvp]["engine_trait_hooks"]) != list(expected_hooks):
            raise RuntimeError(f"trait hooks mismatch for {mvp}")

    return {
        "schema": "srd_race_layer_v1",
        "source_pin": "data/srd/5e-bits-2014/5e-SRD-Races.json",
        "pin_git_sha": PIN_SHA,
        "extractor": "scripts/extract_srd51_race_layer.py",
        "pin_catalog_count": pin_catalog_count,
        "mvp_playable_count": mvp_count,
        "reference_only_count": reference_count,
        "engine_mvp_race_trait_hooks": {k: list(v) for k, v in sorted(ENGINE_MVP_RACE_TRAIT_HOOKS.items())},
        "chapter_one_mvp_races": sorted(mvp_keys),
        "races": dict(sorted(races.items())),
    }


def _render_test(artifact: dict) -> str:
    pin_count = artifact["pin_catalog_count"]
    mvp_count = artifact["mvp_playable_count"]
    ref_count = artifact["reference_only_count"]
    mvp_repr = ", ".join(f'"{k}"' for k in artifact["chapter_one_mvp_races"])
    dwarf_hooks = ", ".join(f'"{h}"' for h in artifact["races"]["dwarf"]["engine_trait_hooks"])
    return f'''"""CI kotva: SRD layer 2 races — pin + Ch1 MVP hooks (GENERATED).

Regenerate — do not hand-edit counts:

    PYTHONPATH=. python scripts/extract_srd51_race_layer.py
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from app.engine import srd_race_facts
from app.engine.ruleset_v1 import MVP_RACES

pytestmark = pytest.mark.regress

REPO = Path(__file__).resolve().parents[1]
ARTIFACT_PATH = REPO / "data" / "srd" / "srd51_race_hooks.json"

_EXPECTED_PIN_RACE_COUNT = {pin_count}
_EXPECTED_MVP_PLAYABLE_COUNT = {mvp_count}
_EXPECTED_REFERENCE_ONLY_COUNT = {ref_count}
_CHAPTER_ONE_MVP_RACES = ({mvp_repr})
_DWARF_TRAIT_HOOKS = ({dwarf_hooks})


def test_race_artifact_schema():
    data = json.loads(ARTIFACT_PATH.read_text(encoding="utf-8"))
    assert data["schema"] == "srd_race_layer_v1"
    assert data["pin_catalog_count"] == _EXPECTED_PIN_RACE_COUNT
    assert data["mvp_playable_count"] == _EXPECTED_MVP_PLAYABLE_COUNT
    assert data["reference_only_count"] == _EXPECTED_REFERENCE_ONLY_COUNT
    assert len(data["races"]) == _EXPECTED_PIN_RACE_COUNT
    assert ARTIFACT_PATH.stat().st_size > 1500


def test_race_facts_counts_match_artifact():
    assert srd_race_facts.pin_race_count() == _EXPECTED_PIN_RACE_COUNT
    assert srd_race_facts.mvp_playable_count() == _EXPECTED_MVP_PLAYABLE_COUNT
    assert srd_race_facts.reference_only_count() == _EXPECTED_REFERENCE_ONLY_COUNT


def test_chapter_one_mvp_races_match_hooks():
    assert tuple(srd_race_facts.chapter_one_mvp_races()) == _CHAPTER_ONE_MVP_RACES
    assert frozenset(srd_race_facts.chapter_one_mvp_races()) == MVP_RACES


def test_mvp_race_facts_resolve_from_layer():
    dwarf = srd_race_facts.resolve_race_facts_from_pin("dwarf")
    assert dwarf is not None
    assert dwarf.speed_ft == 25
    assert dwarf.size == "Medium"
    assert ("constitution", 2) in dwarf.ability_bonuses
    halfling = srd_race_facts.resolve_race_facts_from_pin("halfling")
    assert halfling is not None
    assert halfling.speed_ft == 25
    assert halfling.size == "Small"


def test_mvp_trait_hooks_on_layer_records():
    hooks = srd_race_facts.mvp_engine_trait_hooks("dwarf")
    assert tuple(hooks) == _DWARF_TRAIT_HOOKS
    rec = srd_race_facts.race_layer_record("dragonborn")
    assert rec.classification == "reference_only"
    assert rec.engine_trait_hooks == ()


def test_race_pin_coverage_report_matches_layer():
    report = srd_race_facts.compute_race_pin_coverage()
    assert report.pin_race_count == _EXPECTED_PIN_RACE_COUNT
    assert report.mvp_race_count == _EXPECTED_MVP_PLAYABLE_COUNT
    assert report.mvp_with_pin_facts == _EXPECTED_MVP_PLAYABLE_COUNT
'''


def main() -> None:
    artifact = build_artifact()
    OUT_PATH.write_text(json.dumps(artifact, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    TEST_PATH.write_text(_render_test(artifact), encoding="utf-8")
    print(
        f"wrote {OUT_PATH} ({artifact['pin_catalog_count']} races, "
        f"{artifact['mvp_playable_count']} MVP playable)"
    )
    print(f"wrote {TEST_PATH}")


if __name__ == "__main__":
    main()