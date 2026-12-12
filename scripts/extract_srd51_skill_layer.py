"""SRD layer 2 — skill pin records + Chapter One bandit-camp DC / proficiency hooks.

Regenerate artifact and pytest kotva:

    PYTHONPATH=. python scripts/extract_srd51_skill_layer.py

Output:
- ``data/srd/srd51_skill_hooks.json``
- ``tests/test_srd_skill_layer.py`` (generated constants — do not hand-edit counts)
"""

from __future__ import annotations

import json
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
OUT_PATH = REPO / "data" / "srd" / "srd51_skill_hooks.json"
TEST_PATH = REPO / "tests" / "test_srd_skill_layer.py"
CHAPTER_ONE_HOOKS_PATH = REPO / "data" / "srd" / "srd51_chapter_one_hooks.json"

_PIN_ABILITY_TO_ENGINE: dict[str, str] = {
    "str": "strength",
    "dex": "dexterity",
    "con": "constitution",
    "int": "intelligence",
    "wis": "wisdom",
    "cha": "charisma",
}

# Chapter One skill-challenge entity slots (metadata only — DCs live in chapter_one_hooks).
ENGINE_CHAPTER_ONE_SKILL_HOOKS: dict[str, tuple[str, ...]] = {
    "Stealth": ("bandit_camp_stealth",),
    "Persuasion": ("bandit_camp_social",),
    "Deception": ("bandit_camp_social",),
    "Intimidation": ("bandit_camp_social",),
}


def _engine_ability(pin_index: str, engine_abilities: frozenset[str]) -> str | None:
    key = str(pin_index or "").strip().casefold()
    if key in engine_abilities:
        return key
    mapped = _PIN_ABILITY_TO_ENGINE.get(key)
    if mapped in engine_abilities:
        return mapped
    return None


def _pin_desc(row: dict) -> str:
    desc = row.get("desc")
    if isinstance(desc, list):
        return " ".join(str(part) for part in desc).strip()
    if isinstance(desc, str):
        return desc.strip()
    return ""


def _record_from_pin(row: dict, *, engine_abilities: frozenset[str]) -> dict:
    pin_index = str(row.get("index") or "")
    engine_name = str(row.get("name") or pin_index)
    ability_block = row.get("ability_score")
    pin_ability_index = ""
    if isinstance(ability_block, dict) and ability_block.get("index"):
        pin_ability_index = str(ability_block["index"])
    engine_ability = _engine_ability(pin_ability_index, engine_abilities)
    if engine_ability is None:
        raise RuntimeError(f"skill {pin_index!r} missing ability mapping")
    hooks = list(ENGINE_CHAPTER_ONE_SKILL_HOOKS.get(engine_name, ()))
    return {
        "index": pin_index,
        "pin_name": engine_name,
        "engine_skill_name": engine_name,
        "engine_ability": engine_ability,
        "pin_ability_index": pin_ability_index,
        "pin_desc_preview": _pin_desc(row)[:240],
        "pin_url": row.get("url"),
        "classification": "engine_playable",
        "chapter_one_hooks": hooks,
    }


def build_artifact() -> dict:
    from app.engine.catalog import ABILITY_ORDER
    from app.engine.character_creation import SKILL_ABILITIES
    from app.engine.srd_catalog import PIN_SHA, pinned_rows

    engine_abilities = frozenset(ABILITY_ORDER)
    ch1 = json.loads(CHAPTER_ONE_HOOKS_PATH.read_text(encoding="utf-8"))
    bandit = ch1["bandit_camp"]
    assert isinstance(bandit, dict)

    expected_stealth = str(bandit["stealth_skill"])
    expected_social = tuple(str(s) for s in bandit["social_skills"])
    assert expected_stealth in ENGINE_CHAPTER_ONE_SKILL_HOOKS
    for social in expected_social:
        assert social in ENGINE_CHAPTER_ONE_SKILL_HOOKS

    skills: dict[str, dict] = {}
    for row in pinned_rows("skills"):
        pin_index = str(row.get("index") or "")
        if not pin_index:
            continue
        rec = _record_from_pin(row, engine_abilities=engine_abilities)
        skills[pin_index] = rec

    pin_catalog_count = len(skills)
    if pin_catalog_count != 18:
        raise RuntimeError(f"expected 18 SRD skills in pin, got {pin_catalog_count}")

    engine_names_from_pin = {rec["engine_skill_name"] for rec in skills.values()}
    if engine_names_from_pin != set(SKILL_ABILITIES):
        missing_engine = sorted(set(SKILL_ABILITIES) - engine_names_from_pin)
        missing_pin = sorted(engine_names_from_pin - set(SKILL_ABILITIES))
        raise RuntimeError(
            f"SKILL_ABILITIES mismatch: missing_engine={missing_engine} missing_pin={missing_pin}"
        )

    for engine_name, ability in SKILL_ABILITIES.items():
        pin_row = next(r for r in skills.values() if r["engine_skill_name"] == engine_name)
        if pin_row["engine_ability"] != ability:
            raise RuntimeError(
                f"ability parity failed for {engine_name!r}: "
                f"pin layer {pin_row['engine_ability']!r} != SKILL_ABILITIES {ability!r}"
            )

    ch1_hook_count = sum(1 for rec in skills.values() if rec["chapter_one_hooks"])
    if ch1_hook_count != 4:
        raise RuntimeError(f"expected 4 Chapter One hooked skills, got {ch1_hook_count}")

    chapter_one_bandit_camp = {
        "stealth_skill": expected_stealth,
        "stealth_dc": int(bandit["stealth_dc"]),
        "social_skills": list(expected_social),
        "social_dc": int(bandit["social_dc"]),
        "social_dc_alerted_bonus": int(bandit["social_dc_alerted_bonus"]),
    }

    return {
        "schema": "srd_skill_layer_v1",
        "source_pin": "data/srd/5e-bits-2014/5e-SRD-Skills.json",
        "pin_git_sha": PIN_SHA,
        "extractor": "scripts/extract_srd51_skill_layer.py",
        "pin_catalog_count": pin_catalog_count,
        "engine_playable_count": pin_catalog_count,
        "chapter_one_hooked_skill_count": ch1_hook_count,
        "engine_chapter_one_skill_hooks": {
            k: list(v) for k, v in sorted(ENGINE_CHAPTER_ONE_SKILL_HOOKS.items())
        },
        "chapter_one_bandit_camp": chapter_one_bandit_camp,
        "skills": dict(sorted(skills.items())),
    }


def _render_test(artifact: dict) -> str:
    pin_count = artifact["pin_catalog_count"]
    ch1_count = artifact["chapter_one_hooked_skill_count"]
    bandit = artifact["chapter_one_bandit_camp"]
    stealth_dc = bandit["stealth_dc"]
    social_dc = bandit["social_dc"]
    social_bonus = bandit["social_dc_alerted_bonus"]
    social_skills = ", ".join(f'"{s}"' for s in bandit["social_skills"])
    return f'''"""CI kotva: SRD layer 2 skills — pin + Ch1 DC hooks (GENERATED).

Regenerate — do not hand-edit counts:

    PYTHONPATH=. python scripts/extract_srd51_skill_layer.py
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from app.engine import srd_skill_facts
from app.engine.character_creation import SKILL_ABILITIES
from app.engine.srd_chapter_one_facts import (
    BANDIT_CAMP_SOCIAL_DC,
    BANDIT_CAMP_SOCIAL_DC_ALERTED_BONUS,
    BANDIT_CAMP_SOCIAL_SKILL_KEYS,
    BANDIT_CAMP_STEALTH_DC,
    BANDIT_CAMP_STEALTH_SKILL_KEY,
)

pytestmark = pytest.mark.regress

REPO = Path(__file__).resolve().parents[1]
ARTIFACT_PATH = REPO / "data" / "srd" / "srd51_skill_hooks.json"

_EXPECTED_PIN_SKILL_COUNT = {pin_count}
_EXPECTED_CHAPTER_ONE_HOOKED_COUNT = {ch1_count}
_EXPECTED_STEALTH_DC = {stealth_dc}
_EXPECTED_SOCIAL_DC = {social_dc}
_EXPECTED_SOCIAL_ALERTED_BONUS = {social_bonus}
_CHAPTER_ONE_SOCIAL_SKILLS = ({social_skills})


def test_skill_artifact_schema():
    data = json.loads(ARTIFACT_PATH.read_text(encoding="utf-8"))
    assert data["schema"] == "srd_skill_layer_v1"
    assert data["pin_catalog_count"] == _EXPECTED_PIN_SKILL_COUNT
    assert data["chapter_one_hooked_skill_count"] == _EXPECTED_CHAPTER_ONE_HOOKED_COUNT
    assert len(data["skills"]) == _EXPECTED_PIN_SKILL_COUNT
    assert ARTIFACT_PATH.stat().st_size > 2000


def test_skill_facts_counts_match_artifact():
    assert srd_skill_facts.pin_skill_count() == _EXPECTED_PIN_SKILL_COUNT
    assert srd_skill_facts.chapter_one_hooked_skill_count() == _EXPECTED_CHAPTER_ONE_HOOKED_COUNT


def test_chapter_one_bandit_camp_dcs_match_layer():
    camp = srd_skill_facts.chapter_one_bandit_camp_hooks()
    assert camp.stealth_skill == BANDIT_CAMP_STEALTH_SKILL_KEY
    assert camp.stealth_dc == _EXPECTED_STEALTH_DC == BANDIT_CAMP_STEALTH_DC == 13
    assert camp.social_dc == _EXPECTED_SOCIAL_DC == BANDIT_CAMP_SOCIAL_DC == 14
    assert camp.social_dc_alerted_bonus == _EXPECTED_SOCIAL_ALERTED_BONUS == BANDIT_CAMP_SOCIAL_DC_ALERTED_BONUS
    assert tuple(camp.social_skills) == _CHAPTER_ONE_SOCIAL_SKILLS == BANDIT_CAMP_SOCIAL_SKILL_KEYS


def test_skill_abilities_match_character_creation():
    for skill_name, ability in SKILL_ABILITIES.items():
        assert srd_skill_facts.skill_ability_from_layer(skill_name) == ability


def test_chapter_one_hooks_on_stealth_and_social_skills():
    stealth = srd_skill_facts.skill_layer_record("stealth")
    assert stealth.engine_skill_name == "Stealth"
    assert "bandit_camp_stealth" in stealth.chapter_one_hooks
    for social in _CHAPTER_ONE_SOCIAL_SKILLS:
        pin_index = srd_skill_facts.pin_index_for_engine_skill(social)
        rec = srd_skill_facts.skill_layer_record(pin_index)
        assert "bandit_camp_social" in rec.chapter_one_hooks


def test_skill_pin_coverage_report_matches_layer():
    report = srd_skill_facts.compute_skill_pin_coverage()
    assert report.pin_skill_count == _EXPECTED_PIN_SKILL_COUNT
    assert report.engine_skill_count == len(SKILL_ABILITIES)
    assert report.engine_with_pin_abilities == _EXPECTED_PIN_SKILL_COUNT
'''


def main() -> None:
    artifact = build_artifact()
    OUT_PATH.write_text(json.dumps(artifact, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    TEST_PATH.write_text(_render_test(artifact), encoding="utf-8")
    print(
        f"wrote {OUT_PATH} ({artifact['pin_catalog_count']} skills, "
        f"{artifact['chapter_one_hooked_skill_count']} Ch1 hooks)"
    )
    print(f"wrote {TEST_PATH}")


if __name__ == "__main__":
    main()