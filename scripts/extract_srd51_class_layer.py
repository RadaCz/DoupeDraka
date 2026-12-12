"""SRD layer 2 — class pin records + Chapter One MVP feature hooks (not bulk 12-class mechanics).

Regenerate artifact and pytest kotva:

    PYTHONPATH=. python scripts/extract_srd51_class_layer.py

Output:
- ``data/srd/srd51_class_hooks.json``
- ``tests/test_srd_class_layer.py`` (generated constants — do not hand-edit counts)
"""

from __future__ import annotations

import json
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
OUT_PATH = REPO / "data" / "srd" / "srd51_class_hooks.json"
TEST_PATH = REPO / "tests" / "test_srd_class_layer.py"
CHAPTER_ONE_HOOKS_PATH = REPO / "data" / "srd" / "srd51_chapter_one_hooks.json"

_PIN_ABILITY_TO_ENGINE: dict[str, str] = {
    "str": "strength",
    "dex": "dexterity",
    "con": "constitution",
    "int": "intelligence",
    "wis": "wisdom",
    "cha": "charisma",
}

# Chapter One P1 feature entity slots wired in class_features (metadata only).
ENGINE_MVP_CLASS_FEATURE_HOOKS: dict[str, tuple[str, ...]] = {
    "fighter": (
        "second_wind",
        "use_action_surge",
        "fighting_style_dueling",
        "extra_attack",
    ),
    "rogue": (
        "sneak_attack",
        "combat_hide",
        "cunning_action",
        "uncanny_dodge",
    ),
    "cleric": (
        "channel_divinity",
        "channel_divinity_turn_undead",
        "channel_divinity_preserve_life",
    ),
    "wizard": (
        "use_arcane_recovery",
        "spellcasting",
    ),
}


def _engine_ability(pin_index: str, engine_abilities: frozenset[str]) -> str | None:
    key = str(pin_index or "").strip().casefold()
    if key in engine_abilities:
        return key
    mapped = _PIN_ABILITY_TO_ENGINE.get(key)
    if mapped in engine_abilities:
        return mapped
    return None


def _saving_throws(row: dict, engine_abilities: frozenset[str]) -> list[str]:
    profs = row.get("saving_throws")
    if not isinstance(profs, list):
        return []
    out: list[str] = []
    for item in profs:
        if isinstance(item, dict) and item.get("index"):
            name = _engine_ability(str(item["index"]), engine_abilities)
            if name:
                out.append(name)
    return out


def _subclass_indexes(row: dict) -> list[str]:
    subs = row.get("subclasses")
    if not isinstance(subs, list):
        return []
    return sorted(str(item["index"]) for item in subs if isinstance(item, dict) and item.get("index"))


def _spellcasting_fields(row: dict, engine_abilities: frozenset[str]) -> tuple[int | None, str | None]:
    block = row.get("spellcasting")
    if not isinstance(block, dict):
        return None, None
    level = block.get("level")
    spell_level = int(level) if level is not None else None
    ability = block.get("spellcasting_ability")
    spell_ability = None
    if isinstance(ability, dict) and ability.get("index"):
        spell_ability = _engine_ability(str(ability["index"]), engine_abilities)
    return spell_level, spell_ability


def _record_from_pin(row: dict, *, mvp_keys: frozenset[str], engine_abilities: frozenset[str]) -> dict:
    pin_index = str(row.get("index") or "")
    hit_die = row.get("hit_die")
    try:
        hd = int(hit_die) if hit_die is not None else 0
    except (TypeError, ValueError):
        hd = 0
    choices = row.get("proficiency_choices")
    choice_count = 0
    if isinstance(choices, list) and choices:
        first = choices[0]
        if isinstance(first, dict) and first.get("choose") is not None:
            choice_count = int(first["choose"])
    spell_level, spell_ability = _spellcasting_fields(row, engine_abilities)
    classification = "mvp_playable" if pin_index in mvp_keys else "reference_only"
    hooks: list[str] = []
    if classification == "mvp_playable":
        hooks = list(ENGINE_MVP_CLASS_FEATURE_HOOKS.get(pin_index, ()))
    return {
        "index": pin_index,
        "pin_name": str(row.get("name") or pin_index),
        "pin_url": row.get("url"),
        "hit_die": hd,
        "saving_throw_proficiencies": _saving_throws(row, engine_abilities),
        "proficiency_choices_count": choice_count,
        "spellcasting_level": spell_level,
        "spellcasting_ability": spell_ability,
        "subclass_indexes": _subclass_indexes(row),
        "classification": classification,
        "engine_feature_hooks": hooks,
    }


def build_artifact() -> dict:
    from app.engine.catalog import ABILITY_ORDER
    from app.engine.ruleset_v1 import MVP_CLASSES
    from app.engine.srd_catalog import PIN_SHA, pinned_rows

    engine_abilities = frozenset(ABILITY_ORDER)
    mvp_keys = frozenset(MVP_CLASSES)
    ch1 = json.loads(CHAPTER_ONE_HOOKS_PATH.read_text(encoding="utf-8"))
    ch1_mvp = frozenset(str(k).casefold() for k in (ch1.get("mvp_classes") or []))
    if ch1_mvp != mvp_keys:
        raise RuntimeError(f"chapter_one_hooks mvp_classes {sorted(ch1_mvp)!r} != MVP_CLASSES {sorted(mvp_keys)!r}")

    classes: dict[str, dict] = {}
    mvp_count = 0
    reference_count = 0
    for row in pinned_rows("classes"):
        pin_index = str(row.get("index") or "")
        if not pin_index:
            continue
        rec = _record_from_pin(row, mvp_keys=mvp_keys, engine_abilities=engine_abilities)
        classes[pin_index] = rec
        if rec["classification"] == "mvp_playable":
            mvp_count += 1
        else:
            reference_count += 1

    pin_catalog_count = len(classes)
    if pin_catalog_count != 12:
        raise RuntimeError(f"expected 12 SRD classes in pin, got {pin_catalog_count}")
    if mvp_count != 4:
        raise RuntimeError(f"expected 4 MVP classes, got {mvp_count}")

    for mvp in sorted(mvp_keys):
        if mvp not in classes:
            raise RuntimeError(f"MVP class {mvp!r} missing from pin extract")
        expected_hooks = ENGINE_MVP_CLASS_FEATURE_HOOKS.get(mvp, ())
        if list(classes[mvp]["engine_feature_hooks"]) != list(expected_hooks):
            raise RuntimeError(f"feature hooks mismatch for {mvp}")

    return {
        "schema": "srd_class_layer_v1",
        "source_pin": "data/srd/5e-bits-2014/5e-SRD-Classes.json",
        "pin_git_sha": PIN_SHA,
        "extractor": "scripts/extract_srd51_class_layer.py",
        "pin_catalog_count": pin_catalog_count,
        "mvp_playable_count": mvp_count,
        "reference_only_count": reference_count,
        "engine_mvp_class_feature_hooks": {
            k: list(v) for k, v in sorted(ENGINE_MVP_CLASS_FEATURE_HOOKS.items())
        },
        "chapter_one_mvp_classes": sorted(mvp_keys),
        "classes": dict(sorted(classes.items())),
    }


def _render_test(artifact: dict) -> str:
    pin_count = artifact["pin_catalog_count"]
    mvp_count = artifact["mvp_playable_count"]
    ref_count = artifact["reference_only_count"]
    mvp_repr = ", ".join(f'"{k}"' for k in artifact["chapter_one_mvp_classes"])
    fighter_hooks = ", ".join(f'"{h}"' for h in artifact["classes"]["fighter"]["engine_feature_hooks"])
    return f'''"""CI kotva: SRD layer 2 classes — pin + Ch1 MVP hooks (GENERATED).

Regenerate — do not hand-edit counts:

    PYTHONPATH=. python scripts/extract_srd51_class_layer.py
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from app.engine import srd_class_facts
from app.engine.ruleset_v1 import MVP_CLASSES

pytestmark = pytest.mark.regress

REPO = Path(__file__).resolve().parents[1]
ARTIFACT_PATH = REPO / "data" / "srd" / "srd51_class_hooks.json"

_EXPECTED_PIN_CLASS_COUNT = {pin_count}
_EXPECTED_MVP_PLAYABLE_COUNT = {mvp_count}
_EXPECTED_REFERENCE_ONLY_COUNT = {ref_count}
_CHAPTER_ONE_MVP_CLASSES = ({mvp_repr})
_FIGHTER_FEATURE_HOOKS = ({fighter_hooks})


def test_class_artifact_schema():
    data = json.loads(ARTIFACT_PATH.read_text(encoding="utf-8"))
    assert data["schema"] == "srd_class_layer_v1"
    assert data["pin_catalog_count"] == _EXPECTED_PIN_CLASS_COUNT
    assert data["mvp_playable_count"] == _EXPECTED_MVP_PLAYABLE_COUNT
    assert data["reference_only_count"] == _EXPECTED_REFERENCE_ONLY_COUNT
    assert len(data["classes"]) == _EXPECTED_PIN_CLASS_COUNT
    assert ARTIFACT_PATH.stat().st_size > 2000


def test_class_facts_counts_match_artifact():
    assert srd_class_facts.pin_class_count() == _EXPECTED_PIN_CLASS_COUNT
    assert srd_class_facts.mvp_playable_count() == _EXPECTED_MVP_PLAYABLE_COUNT
    assert srd_class_facts.reference_only_count() == _EXPECTED_REFERENCE_ONLY_COUNT


def test_chapter_one_mvp_classes_match_hooks():
    assert tuple(srd_class_facts.chapter_one_mvp_classes()) == _CHAPTER_ONE_MVP_CLASSES
    assert frozenset(srd_class_facts.chapter_one_mvp_classes()) == MVP_CLASSES


def test_mvp_class_facts_resolve_from_layer():
    fighter = srd_class_facts.resolve_class_facts_from_pin("fighter")
    assert fighter is not None
    assert fighter.hit_die == 10
    assert fighter.saving_throw_proficiencies == ("strength", "constitution")
    wizard = srd_class_facts.resolve_class_facts_from_pin("wizard")
    assert wizard is not None
    assert wizard.spellcasting_ability == "intelligence"


def test_mvp_feature_hooks_on_layer_records():
    hooks = srd_class_facts.mvp_engine_feature_hooks("fighter")
    assert tuple(hooks) == _FIGHTER_FEATURE_HOOKS
    rec = srd_class_facts.class_layer_record("barbarian")
    assert rec.classification == "reference_only"
    assert rec.engine_feature_hooks == ()


def test_class_pin_coverage_report_matches_layer():
    report = srd_class_facts.compute_class_pin_coverage()
    assert report.pin_class_count == _EXPECTED_PIN_CLASS_COUNT
    assert report.mvp_class_count == _EXPECTED_MVP_PLAYABLE_COUNT
    assert report.mvp_with_pin_facts == _EXPECTED_MVP_PLAYABLE_COUNT
'''


def main() -> None:
    artifact = build_artifact()
    OUT_PATH.write_text(json.dumps(artifact, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    TEST_PATH.write_text(_render_test(artifact), encoding="utf-8")
    print(
        f"wrote {OUT_PATH} ({artifact['pin_catalog_count']} classes, "
        f"{artifact['mvp_playable_count']} MVP playable)"
    )
    print(f"wrote {TEST_PATH}")


if __name__ == "__main__":
    main()