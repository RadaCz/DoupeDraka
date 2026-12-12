"""SRD layer 2 — Chapter One monster templates + pin hooks (not bulk 334 import).

Regenerate artifact and pytest kotva:

    PYTHONPATH=. python scripts/extract_srd51_monster_layer.py

Output:
- ``data/srd/srd51_monster_hooks.json``
- ``tests/test_srd_monster_layer.py`` (generated constants — do not hand-edit counts)
"""

from __future__ import annotations

import json
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
OUT_PATH = REPO / "data" / "srd" / "srd51_monster_hooks.json"
TEST_PATH = REPO / "tests" / "test_srd_monster_layer.py"
CHAPTER_ONE_HOOKS_PATH = REPO / "data" / "srd" / "srd51_chapter_one_hooks.json"

ENGINE_MONSTER_TO_PIN: dict[str, str] = {
    "animated_armor": "animated-armor",
    "bandit_captain": "bandit-captain",
    "giant_spider": "giant-spider",
    "dire_wolf": "dire-wolf",
}

ENGINE_KEYS_WITHOUT_PIN: frozenset[str] = frozenset({"bandit_captain_alerted", "bell_warden"})


def _monster_pin_index(engine_key: str) -> str | None:
    key = str(engine_key or "").strip().casefold()
    if key in ENGINE_KEYS_WITHOUT_PIN:
        return None
    return ENGINE_MONSTER_TO_PIN.get(key, key.replace("_", "-"))


def _scalar_ac(armor_class: object) -> int | None:
    if isinstance(armor_class, (int, float)):
        return int(armor_class)
    if isinstance(armor_class, list):
        for item in armor_class:
            if isinstance(item, dict) and item.get("value") is not None:
                return int(item["value"])
    return None


def _tuple_str_list(values: object) -> list[str]:
    if not isinstance(values, list):
        return []
    out: list[str] = []
    for item in values:
        if isinstance(item, str) and item.strip():
            out.append(item.strip().casefold())
        elif isinstance(item, dict) and item.get("index"):
            out.append(str(item["index"]).casefold())
    return sorted(out)


def _special_ability_names(row: dict) -> list[str]:
    block = row.get("special_abilities")
    if not isinstance(block, list):
        return []
    return sorted(str(item["name"]) for item in block if isinstance(item, dict) and item.get("name"))


def _action_names(row: dict) -> list[str]:
    actions = row.get("actions")
    if not isinstance(actions, list):
        return []
    return sorted(str(item["name"]) for item in actions if isinstance(item, dict) and item.get("name"))


def _record_for_engine_key(engine_key: str, pin_row: dict) -> dict:
    pin_index = str(pin_row.get("index") or "")
    hp = pin_row.get("hit_points")
    if hp is None and pin_row.get("hit_points_roll"):
        hp = pin_row.get("hit_points_roll")
    cr = pin_row.get("challenge_rating")
    return {
        "engine_key": engine_key,
        "pin_index": pin_index,
        "pin_name": str(pin_row.get("name") or pin_index),
        "pin_url": pin_row.get("url"),
        "armor_class": _scalar_ac(pin_row.get("armor_class")),
        "hit_points": int(hp) if hp is not None else None,
        "xp": int(pin_row["xp"]) if pin_row.get("xp") is not None else None,
        "challenge_rating": float(cr) if cr is not None else None,
        "damage_vulnerabilities": _tuple_str_list(pin_row.get("damage_vulnerabilities")),
        "damage_resistances": _tuple_str_list(pin_row.get("damage_resistances")),
        "damage_immunities": _tuple_str_list(pin_row.get("damage_immunities")),
        "condition_immunities": _tuple_str_list(pin_row.get("condition_immunities")),
        "special_ability_names": _special_ability_names(pin_row),
        "action_names": _action_names(pin_row),
        "classification": "pin_template",
    }


def _house_record(engine_key: str) -> dict:
    return {
        "engine_key": engine_key,
        "pin_index": None,
        "pin_name": None,
        "classification": "house_template",
    }


def build_artifact() -> dict:
    from app.engine.encounters import MONSTERS
    from app.engine.srd_catalog import PIN_SHA, pinned_rows

    pin_by_index = {str(row.get("index") or ""): row for row in pinned_rows("monsters")}
    pin_catalog_count = len(pin_by_index)

    templates: dict[str, dict] = {}
    pin_matched = 0
    house_count = 0
    for engine_key in sorted(MONSTERS):
        pin_index = _monster_pin_index(engine_key)
        if pin_index is None:
            templates[engine_key] = _house_record(engine_key)
            house_count += 1
            continue
        pin_row = pin_by_index.get(pin_index)
        if pin_row is None:
            raise RuntimeError(f"engine monster {engine_key!r} pin {pin_index!r} missing from catalog")
        templates[engine_key] = _record_for_engine_key(engine_key, pin_row)
        pin_matched += 1

    ch1 = json.loads(CHAPTER_ONE_HOOKS_PATH.read_text(encoding="utf-8"))
    p0_bandit = list(ch1.get("p0_bandit_monsters") or [])
    for key in p0_bandit:
        if key not in templates:
            raise RuntimeError(f"p0_bandit_monsters key {key!r} not in MONSTERS templates")

    return {
        "schema": "srd_monster_layer_v1",
        "source_pin": "data/srd/5e-bits-2014/5e-SRD-Monsters.json",
        "pin_git_sha": PIN_SHA,
        "extractor": "scripts/extract_srd51_monster_layer.py",
        "pin_catalog_count": pin_catalog_count,
        "engine_template_count": len(MONSTERS),
        "engine_pin_matched_count": pin_matched,
        "engine_house_without_pin_count": house_count,
        "engine_monster_to_pin": dict(sorted(ENGINE_MONSTER_TO_PIN.items())),
        "engine_keys_without_pin": sorted(ENGINE_KEYS_WITHOUT_PIN),
        "chapter_one_p0_bandit_monsters": p0_bandit,
        "monster_templates": templates,
    }


def _render_test(artifact: dict) -> str:
    template_count = artifact["engine_template_count"]
    pin_matched = artifact["engine_pin_matched_count"]
    house_count = artifact["engine_house_without_pin_count"]
    catalog_count = artifact["pin_catalog_count"]
    p0_repr = ", ".join(f'"{k}"' for k in artifact["chapter_one_p0_bandit_monsters"])
    return f'''"""CI kotva: SRD layer 2 monsters — Chapter One templates (GENERATED).

Regenerate — do not hand-edit counts:

    PYTHONPATH=. python scripts/extract_srd51_monster_layer.py
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from app.engine import srd_monster_facts
from app.engine.encounters import MONSTERS
from app.engine.srd_monster_traits import compute_monster_pin_coverage, resolve_monster_combat_facts_from_pin

pytestmark = pytest.mark.regress

REPO = Path(__file__).resolve().parents[1]
ARTIFACT_PATH = REPO / "data" / "srd" / "srd51_monster_hooks.json"

_EXPECTED_ENGINE_TEMPLATE_COUNT = {template_count}
_EXPECTED_PIN_MATCHED_COUNT = {pin_matched}
_EXPECTED_HOUSE_COUNT = {house_count}
_EXPECTED_PIN_CATALOG_COUNT = {catalog_count}
_P0_BANDIT_MONSTERS = ({p0_repr})


def test_monster_artifact_schema():
    data = json.loads(ARTIFACT_PATH.read_text(encoding="utf-8"))
    assert data["schema"] == "srd_monster_layer_v1"
    assert data["engine_template_count"] == _EXPECTED_ENGINE_TEMPLATE_COUNT
    assert data["engine_pin_matched_count"] == _EXPECTED_PIN_MATCHED_COUNT
    assert data["engine_house_without_pin_count"] == _EXPECTED_HOUSE_COUNT
    assert data["pin_catalog_count"] == _EXPECTED_PIN_CATALOG_COUNT
    assert len(data["monster_templates"]) == _EXPECTED_ENGINE_TEMPLATE_COUNT
    assert ARTIFACT_PATH.stat().st_size > 1500


def test_monster_facts_counts_match_artifact():
    assert srd_monster_facts.engine_template_count() == _EXPECTED_ENGINE_TEMPLATE_COUNT
    assert srd_monster_facts.engine_pin_matched_count() == _EXPECTED_PIN_MATCHED_COUNT
    assert srd_monster_facts.pin_catalog_count() == _EXPECTED_PIN_CATALOG_COUNT


def test_every_monsters_key_has_layer_record():
    for key in MONSTERS:
        rec = srd_monster_facts.monster_template_record(key)
        assert rec.engine_key == key


def test_p0_bandit_hooks_match_chapter_one():
    hooks = srd_monster_facts.chapter_one_p0_bandit_monsters()
    assert tuple(hooks) == _P0_BANDIT_MONSTERS


def test_pin_coverage_report_matches_layer():
    report = compute_monster_pin_coverage()
    assert report.engine_template_count == _EXPECTED_ENGINE_TEMPLATE_COUNT
    assert report.pin_row_match_count == _EXPECTED_PIN_MATCHED_COUNT
    assert report.house_without_pin == _EXPECTED_HOUSE_COUNT


def test_goblin_pin_facts_resolve_via_traits():
    facts = resolve_monster_combat_facts_from_pin("goblin")
    assert facts is not None
    assert facts.pin_index == "goblin"
    assert facts.primary_melee is not None


def test_house_templates_have_no_pin_in_layer():
    for key in srd_monster_facts.engine_keys_without_pin():
        rec = srd_monster_facts.monster_template_record(key)
        assert rec.pin_index is None
        assert rec.classification == "house_template"
'''


def main() -> None:
    artifact = build_artifact()
    OUT_PATH.write_text(json.dumps(artifact, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    TEST_PATH.write_text(_render_test(artifact), encoding="utf-8")
    print(
        f"wrote {OUT_PATH} ({artifact['engine_template_count']} templates, "
        f"{artifact['engine_pin_matched_count']} pin-matched, catalog {artifact['pin_catalog_count']})"
    )
    print(f"wrote {TEST_PATH}")


if __name__ == "__main__":
    main()