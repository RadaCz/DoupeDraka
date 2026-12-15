"""CI gate: engine condition and damage-type tokens must be in the SRD extract.

The PDF ``SRD_CC_v5.1.pdf`` is gitignored, so CI checks the checked-in JSON
(``data/srd/srd51_conditions_damage.json``). When the PDF is on disk, a second
test re-extracts it and requires the JSON to match.

A token fails closed when the engine references it and it is neither in the
extract nor on the narrow allowlist of tokens that already shipped and are
not SRD 5.1 conditions or damage types. Do not grow that allowlist for a new
combat feature — add the SRD record first.
"""

from __future__ import annotations

import ast
import json
import re
from pathlib import Path

import pytest

pytestmark = pytest.mark.regress

REPO = Path(__file__).resolve().parents[1]
EXTRACT_PATH = REPO / "data" / "srd" / "srd51_conditions_damage.json"
ENGINE_ROOT = REPO / "app" / "engine"
PDF_PATH = REPO / "SRD_CC_v5.1.pdf"

_TOKEN = re.compile(r"^[a-z][a-z0-9_]*$")
_CONDITION_CALLS = frozenset(
    {
        "has_condition",
        "monster_has_condition",
        "apply_player_condition",
        "apply_monster_condition",
        "clear_condition",
    }
)
_DAMAGE_TUPLE_FIELDS = frozenset(
    {
        "damage_vulnerabilities",
        "damage_resistances",
        "damage_immunities",
    }
)

# First-run mismatches already in the engine. Not SRD 5.1 appendix conditions.
KNOWN_NON_SRD_CONDITION_IDS = frozenset(
    {
        "advantage_next_attack",
        "dazed",
        "disadvantage_next_attack",
        "turned",
    }
)
# Dwarven Resilience also accepts the condition name beside the damage type.
KNOWN_NON_SRD_DAMAGE_TYPE_IDS = frozenset({"poisoned"})


def _load_extract() -> dict:
    return json.loads(EXTRACT_PATH.read_text(encoding="utf-8"))


def _normalize_em_dash_spacing(text: str) -> str:
    """Ignore PDF parser whitespace around em dashes, preserving all wording."""
    return re.sub(r"[ \t]*—[ \t]*", "—", text)


def _normalize_entry_definitions(entries: dict) -> dict:
    return {
        key: {
            **entry,
            "definition": _normalize_em_dash_spacing(entry["definition"]),
        }
        for key, entry in entries.items()
    }


def _srd_ids(artifact: dict) -> tuple[set[str], set[str]]:
    conditions = artifact["conditions"]
    damage_types = artifact["damage_types"]
    assert isinstance(conditions, dict) and isinstance(damage_types, dict)
    return set(conditions), set(damage_types)


def _call_name(node: ast.AST) -> str:
    if isinstance(node, ast.Name):
        return node.id
    if isinstance(node, ast.Attribute):
        return node.attr
    return ""


def _is_get_damage_type(node: ast.AST) -> bool:
    if not isinstance(node, ast.Call) or _call_name(node.func) != "get":
        return False
    return any(isinstance(arg, ast.Constant) and arg.value == "damage_type" for arg in node.args)


def _mentions_damage_type(node: ast.AST) -> bool:
    if isinstance(node, ast.Name):
        return node.id == "damage_type"
    if isinstance(node, ast.Attribute):
        return node.attr == "damage_type" or _mentions_damage_type(node.value)
    if isinstance(node, ast.Call):
        parts = [node.func, *node.args]
        return any(_mentions_damage_type(part) for part in parts)
    return False


def _string_tokens(node: ast.AST) -> set[str]:
    found: set[str] = set()
    for child in ast.walk(node):
        if isinstance(child, ast.Constant) and isinstance(child.value, str) and _TOKEN.fullmatch(child.value):
            found.add(child.value)
    return found


def _assignment(node: ast.AST) -> tuple[str | None, ast.AST | None]:
    """Name and value for Assign and AnnAssign. Annotated dicts are AnnAssign."""
    if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name):
        return node.targets[0].id, node.value
    if isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name):
        return node.target.id, node.value
    return None, None


def engine_condition_and_damage_tokens(root: Path = ENGINE_ROOT) -> tuple[set[str], set[str]]:
    """Condition ids and damage types referenced by structured engine code."""
    conditions: set[str] = set()
    damage: set[str] = set()
    for path in sorted(root.rglob("*.py")):
        tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        for node in ast.walk(tree):
            assigned_name, assigned_value = _assignment(node)
            if path.name == "conditions.py" and assigned_name and assigned_name.isupper():
                if (
                    isinstance(assigned_value, ast.Constant)
                    and isinstance(assigned_value.value, str)
                    and _TOKEN.fullmatch(assigned_value.value)
                ):
                    conditions.add(assigned_value.value)
            if (
                path.name == "conditions.py"
                and assigned_name == "SRD_CONDITION_RULES"
                and isinstance(assigned_value, ast.Dict)
            ):
                for key in assigned_value.keys:
                    if isinstance(key, ast.Constant) and isinstance(key.value, str):
                        conditions.add(key.value)
            if assigned_name == "SPELL_DAMAGE_TYPES" and isinstance(assigned_value, ast.Dict):
                damage.update(_string_tokens(assigned_value))
            if (
                assigned_name == "damage_type"
                and isinstance(assigned_value, ast.Constant)
                and isinstance(assigned_value.value, str)
                and assigned_value.value
            ):
                damage.add(assigned_value.value)
            if isinstance(node, ast.Call):
                if _call_name(node.func) in _CONDITION_CALLS and len(node.args) >= 2:
                    arg = node.args[1]
                    if isinstance(arg, ast.Constant) and isinstance(arg.value, str) and _TOKEN.fullmatch(arg.value):
                        conditions.add(arg.value)
                for keyword in node.keywords:
                    if (
                        keyword.arg == "damage_type"
                        and isinstance(keyword.value, ast.Constant)
                        and isinstance(keyword.value.value, str)
                        and keyword.value.value
                    ):
                        damage.add(keyword.value.value)
                    elif keyword.arg in _DAMAGE_TUPLE_FIELDS:
                        damage.update(_string_tokens(keyword.value))
                    elif (
                        keyword.arg == "condition_id"
                        and isinstance(keyword.value, ast.Constant)
                        and isinstance(keyword.value.value, str)
                        and _TOKEN.fullmatch(keyword.value.value)
                    ):
                        conditions.add(keyword.value.value)
            if isinstance(node, ast.BoolOp) and isinstance(node.op, ast.Or):
                if any(_is_get_damage_type(value) for value in node.values):
                    for value in node.values:
                        if (
                            isinstance(value, ast.Constant)
                            and isinstance(value.value, str)
                            and _TOKEN.fullmatch(value.value)
                        ):
                            damage.add(value.value)
            if isinstance(node, ast.Compare) and _mentions_damage_type(node.left):
                for comparator in node.comparators:
                    damage.update(_string_tokens(comparator))
            if isinstance(node, ast.Dict):
                for key, value in zip(node.keys, node.values):
                    if (
                        isinstance(key, ast.Constant)
                        and key.value == "damage_type"
                        and isinstance(value, ast.Constant)
                        and isinstance(value.value, str)
                        and value.value
                    ):
                        damage.add(value.value)
    # JSON field names on pin rows are not damage types (e.g. row.get("damage_immunities")).
    damage -= _DAMAGE_TUPLE_FIELDS
    return conditions, damage


def _unknown(referenced: set[str], official: set[str], allow: frozenset[str]) -> list[str]:
    return sorted(referenced - official - allow)


def test_extract_file_has_conditions_and_damage_types():
    artifact = _load_extract()
    conditions, damage_types = _srd_ids(artifact)
    assert "blinded" in conditions
    assert "prone" in conditions
    assert "fire" in damage_types
    assert "radiant" in damage_types
    assert len(conditions) >= 15
    assert len(damage_types) >= 13
    assert artifact["source_pdf"] == "SRD_CC_v5.1.pdf"
    for key, row in artifact["conditions"].items():
        assert row["name"].casefold() == key
        assert row["definition"].strip()
    for key, row in artifact["damage_types"].items():
        assert row["name"].casefold() == key
        assert row["definition"].strip()


def test_engine_condition_ids_are_in_the_srd_extract_or_allowlist():
    conditions, _damage = engine_condition_and_damage_tokens()
    official, _ = _srd_ids(_load_extract())
    unknown = _unknown(conditions, official, KNOWN_NON_SRD_CONDITION_IDS)
    assert not unknown, (
        "Engine condition ids missing from the SRD extract. "
        "Add them via scripts/extract_srd51_conditions.py, or they are not SRD "
        "conditions and must not ship as a new combat feature:\n  - " + "\n  - ".join(unknown)
    )
    stale = sorted(KNOWN_NON_SRD_CONDITION_IDS - conditions)
    assert not stale, "Allowlist entries the engine no longer references:\n  - " + "\n  - ".join(stale)
    hidden = sorted(KNOWN_NON_SRD_CONDITION_IDS & official)
    assert not hidden, "Allowlist hides an SRD condition:\n  - " + "\n  - ".join(hidden)


def test_engine_damage_types_are_in_the_srd_extract_or_allowlist():
    from app.engine.srd_damage_facts import modeled_spell_damage_types

    _conditions, damage = engine_condition_and_damage_tokens()
    damage |= set(modeled_spell_damage_types().values())
    _, official = _srd_ids(_load_extract())
    unknown = _unknown(damage, official, KNOWN_NON_SRD_DAMAGE_TYPE_IDS)
    assert not unknown, (
        "Engine damage types missing from the SRD extract. "
        "Add them via scripts/extract_srd51_conditions.py:\n  - " + "\n  - ".join(unknown)
    )
    stale = sorted(KNOWN_NON_SRD_DAMAGE_TYPE_IDS - damage)
    assert not stale, "Allowlist entries the engine no longer references:\n  - " + "\n  - ".join(stale)
    hidden = sorted(KNOWN_NON_SRD_DAMAGE_TYPE_IDS & official)
    assert not hidden, "Allowlist hides an SRD damage type:\n  - " + "\n  - ".join(hidden)


def test_unknown_condition_token_fails_closed():
    official, damage = _srd_ids(_load_extract())
    assert _unknown({"hexed"}, official, KNOWN_NON_SRD_CONDITION_IDS) == ["hexed"]
    assert _unknown({"void"}, damage, KNOWN_NON_SRD_DAMAGE_TYPE_IDS) == ["void"]
    assert _unknown({"prone"}, official, KNOWN_NON_SRD_CONDITION_IDS) == []


def test_pdf_comparison_normalizes_em_dash_spacing_without_hiding_word_changes():
    canonical = "Blunt force attacks—hammers, falling, constriction, and the like—deal bludgeoning damage."
    extracted = "Blunt force attacks —hammers, falling, constriction, and the like —deal bludgeoning damage."
    changed_rule = extracted.replace("hammers", "stones")

    assert _normalize_em_dash_spacing(extracted) == _normalize_em_dash_spacing(canonical)
    assert _normalize_em_dash_spacing(changed_rule) != _normalize_em_dash_spacing(canonical)


def test_checked_in_extract_matches_pdf_when_present():
    if not PDF_PATH.is_file():
        pytest.skip("SRD_CC_v5.1.pdf is gitignored and is not in this checkout")
    from scripts.extract_srd51_conditions import build_artifact

    fresh = build_artifact(PDF_PATH)
    artifact = _load_extract()
    assert _normalize_entry_definitions(fresh["conditions"]) == _normalize_entry_definitions(
        artifact["conditions"]
    )
    assert _normalize_entry_definitions(fresh["damage_types"]) == _normalize_entry_definitions(
        artifact["damage_types"]
    )
