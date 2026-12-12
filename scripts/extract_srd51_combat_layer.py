"""SRD layer 2 — combat pin records + Chapter One encounter hooks.

Regenerate artifact and pytest kotva:

    PYTHONPATH=. python scripts/extract_srd51_combat_layer.py

Output:
- ``data/srd/srd51_combat_hooks.json``
- ``tests/test_srd_combat_layer.py`` (generated constants — do not hand-edit counts)
"""

from __future__ import annotations

import json
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
OUT_PATH = REPO / "data" / "srd" / "srd51_combat_hooks.json"
TEST_PATH = REPO / "tests" / "test_srd_combat_layer.py"
COMBAT_JSON = REPO / "data" / "srd" / "srd51_combat.json"
CHAPTER_ONE_HOOKS_PATH = REPO / "data" / "srd" / "srd51_chapter_one_hooks.json"

# SRD standard actions (names in rules text — metadata for Open Intent / narrator honesty).
SRD_STANDARD_ACTIONS: tuple[str, ...] = (
    "Attack",
    "Cast a Spell",
    "Dash",
    "Disengage",
    "Dodge",
    "Help",
    "Hide",
    "Ready",
    "Search",
    "Use an Object",
)

ENGINE_ECONOMY_SLOTS: dict[str, str] = {
    "action": "action_used",
    "bonus_action": "bonus_action_used",
    "reaction": "reaction_used",
}

# Modeled player combat affordances (existing resolvers — hooks only).
ENGINE_MODELED_COMBAT_ACTIONS: dict[str, dict] = {
    "attack": {"srd_labels": ("Attack",), "economy": "action", "resolver": "service_player_combat"},
    "dash": {"srd_labels": ("Dash",), "economy": "action", "resolver": "service_combat_movement.resolve_dash"},
    "disengage": {
        "srd_labels": ("Disengage",),
        "economy": "action",
        "resolver": "service_combat_movement.resolve_disengage",
    },
    "hide": {"srd_labels": ("Hide",), "economy": "bonus_action", "resolver": "class_features.hide"},
    "cast_spell": {"srd_labels": ("Cast a Spell",), "economy": "action", "resolver": "spells"},
    "opportunity_attack": {
        "srd_labels": ("Opportunity Attacks",),
        "economy": "reaction",
        "resolver": "combat_reactions",
    },
    "end_turn": {"srd_labels": ("The Order of Combat",), "economy": "free", "resolver": "service_combat_turn"},
}

PINNED_RULE_KEYS: tuple[str, ...] = (
    "the order of combat",
    "initiative",
    "surprise",
    "actions in combat",
    "making an attack",
    "attack rolls",
    "melee attacks",
    "ranged attacks",
    "opportunity attacks",
    "movement and position",
    "grappling",
    "shoving a creature",
)


def _desc_preview(row: dict, limit: int = 280) -> str:
    return str(row.get("description") or "").strip()[:limit]


def build_artifact() -> dict:
    from app.engine.combat_action_economy import (
        FLAG_ACTION_USED,
        FLAG_BONUS_USED,
        FLAG_REACTION_USED,
    )
    from app.engine.combat_reactions import FLAG_DISENGAGED
    from app.engine.srd_catalog import PIN_SHA

    combat_src = json.loads(COMBAT_JSON.read_text(encoding="utf-8"))
    rules_block = combat_src.get("rules") or {}
    if not isinstance(rules_block, dict):
        raise RuntimeError("srd51_combat.json missing rules dict")

    missing = [k for k in PINNED_RULE_KEYS if k not in rules_block]
    if missing:
        raise RuntimeError(f"pinned combat rules missing from extract: {missing}")

    ch1 = json.loads(CHAPTER_ONE_HOOKS_PATH.read_text(encoding="utf-8"))
    bandit = ch1.get("bandit_camp")
    if not isinstance(bandit, dict):
        raise RuntimeError("chapter_one_hooks missing bandit_camp")

    rules: dict[str, dict] = {}
    for key in PINNED_RULE_KEYS:
        row = rules_block[key]
        rules[key] = {
            "key": key,
            "name": str(row.get("name") or key),
            "pdf_page": row.get("pdf_page"),
            "desc_preview": _desc_preview(row),
        }

    if set(ENGINE_ECONOMY_SLOTS.values()) != {FLAG_ACTION_USED, FLAG_BONUS_USED, FLAG_REACTION_USED}:
        raise RuntimeError("economy flag parity drift vs combat_action_economy")

    chapter_one_bandit_camp = {
        "stealth_skill": str(bandit.get("stealth_skill") or "Stealth"),
        "surprise_rule_key": "surprise",
        "opportunity_attack_rule_key": "opportunity attacks",
        "initiative_rule_key": "initiative",
        "disengage_flag": FLAG_DISENGAGED,
    }

    return {
        "schema": "srd_combat_layer_v1",
        "source_extract": "data/srd/srd51_combat.json",
        "pin_git_sha": PIN_SHA,
        "extractor": "scripts/extract_srd51_combat_layer.py",
        "pinned_rule_count": len(rules),
        "standard_action_count": len(SRD_STANDARD_ACTIONS),
        "engine_modeled_action_count": len(ENGINE_MODELED_COMBAT_ACTIONS),
        "srd_standard_actions": list(SRD_STANDARD_ACTIONS),
        "engine_economy_slots": dict(ENGINE_ECONOMY_SLOTS),
        "engine_modeled_combat_actions": ENGINE_MODELED_COMBAT_ACTIONS,
        "chapter_one_bandit_camp": chapter_one_bandit_camp,
        "rules": dict(sorted(rules.items())),
    }


def _render_test(artifact: dict) -> str:
    rule_count = artifact["pinned_rule_count"]
    std_count = artifact["standard_action_count"]
    modeled_count = artifact["engine_modeled_action_count"]
    return f'''"""CI kotva: SRD layer 2 combat — PDF rules + economy hooks (GENERATED).

Regenerate — do not hand-edit counts:

    PYTHONPATH=. python scripts/extract_srd51_combat_layer.py
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from app.engine import srd_combat_facts
from app.engine.combat_action_economy import (
    FLAG_ACTION_USED,
    FLAG_BONUS_USED,
    FLAG_REACTION_USED,
)

pytestmark = pytest.mark.regress

REPO = Path(__file__).resolve().parents[1]
ARTIFACT_PATH = REPO / "data" / "srd" / "srd51_combat_hooks.json"

_EXPECTED_PINNED_RULE_COUNT = {rule_count}
_EXPECTED_STANDARD_ACTION_COUNT = {std_count}
_EXPECTED_MODELED_ACTION_COUNT = {modeled_count}


def test_combat_artifact_schema():
    data = json.loads(ARTIFACT_PATH.read_text(encoding="utf-8"))
    assert data["schema"] == "srd_combat_layer_v1"
    assert data["pinned_rule_count"] == _EXPECTED_PINNED_RULE_COUNT
    assert data["standard_action_count"] == _EXPECTED_STANDARD_ACTION_COUNT
    assert len(data["rules"]) == _EXPECTED_PINNED_RULE_COUNT
    assert ARTIFACT_PATH.stat().st_size > 1500


def test_combat_facts_counts_match_artifact():
    assert srd_combat_facts.pinned_rule_count() == _EXPECTED_PINNED_RULE_COUNT
    assert srd_combat_facts.standard_action_count() == _EXPECTED_STANDARD_ACTION_COUNT
    assert srd_combat_facts.modeled_action_count() == _EXPECTED_MODELED_ACTION_COUNT


def test_economy_slots_align_with_combat_action_economy():
    slots = srd_combat_facts.engine_economy_slots()
    assert slots["action"] == FLAG_ACTION_USED
    assert slots["bonus_action"] == FLAG_BONUS_USED
    assert slots["reaction"] == FLAG_REACTION_USED


def test_opportunity_attack_rule_present():
    rec = srd_combat_facts.combat_rule_record("opportunity attacks")
    assert "opportunity attack" in rec.desc_preview.casefold()


def test_chapter_one_bandit_camp_combat_hooks():
    camp = srd_combat_facts.chapter_one_bandit_camp_combat_hooks()
    assert camp.surprise_rule_key == "surprise"
    assert camp.opportunity_attack_rule_key == "opportunity attacks"
    assert camp.stealth_skill


def test_modeled_attack_maps_to_srd_standard_action():
    modeled = srd_combat_facts.engine_modeled_combat_action("attack")
    assert modeled.economy == "action"
    assert "Attack" in modeled.srd_labels
'''


def main() -> None:
    artifact = build_artifact()
    OUT_PATH.write_text(json.dumps(artifact, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    TEST_PATH.write_text(_render_test(artifact), encoding="utf-8")
    print(
        f"wrote {OUT_PATH} ({artifact['pinned_rule_count']} rules, "
        f"{artifact['engine_modeled_action_count']} modeled actions)"
    )
    print(f"wrote {TEST_PATH}")


if __name__ == "__main__":
    main()