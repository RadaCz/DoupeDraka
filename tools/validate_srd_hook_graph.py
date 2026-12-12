"""Open5e-style FK graph for SRD hook artifacts + engine resolver symbols.

Validates cross-file pin slugs (Chapter One ↔ layer hooks), duplicate spine
keys, and ENGINE_MODELED resolver strings against importable ``app.engine``
symbols. Complements ``test_srd_extract_gate`` (conditions/damage AST scan),
not a second full SRD inventory.

Research lineage: owner Game SRD AI docs session ``695f7ab0-2c98-486e-b828-e4d28a99a3b0``.
"""

from __future__ import annotations

import importlib
import json
import sys
from pathlib import Path
from typing import Any

REPO = Path(__file__).resolve().parents[1]
SRD = REPO / "data" / "srd"

if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

HOOK_ARTIFACT_NAMES: tuple[str, ...] = (
    "srd51_damage_type_hooks.json",
    "srd51_equipment_hooks.json",
    "srd51_monster_hooks.json",
    "srd51_class_hooks.json",
    "srd51_race_hooks.json",
    "srd51_skill_hooks.json",
    "srd51_combat_hooks.json",
    "srd51_spellcasting_hooks.json",
    "srd51_spell_hooks.json",
    "srd51_chapter_one_hooks.json",
)


def _load(name: str) -> dict[str, Any]:
    path = SRD / name
    data = json.loads(path.read_text(encoding="utf-8"))
    assert isinstance(data, dict)
    return data


def _modeled_resolvers(artifact: dict[str, Any]) -> list[tuple[str, str]]:
    out: list[tuple[str, str]] = []
    for block_key in ("engine_modeled_combat_actions", "engine_modeled_cast_pipeline"):
        block = artifact.get(block_key)
        if not isinstance(block, dict):
            continue
        for hook_id, row in block.items():
            if not isinstance(row, dict):
                continue
            resolver = row.get("resolver")
            if isinstance(resolver, str) and resolver.strip():
                out.append((f"{block_key}.{hook_id}", resolver.strip()))
    return out


# Metadata resolver strings → importable engine surface (class methods allowed).
_RESOLVER_OVERRIDES: dict[str, tuple[str, str, str]] = {
    "service_combat_movement.resolve_dash": (
        "app.engine.service_combat_movement",
        "CombatMovementSurface",
        "resolve_dash",
    ),
    "service_combat_movement.resolve_disengage": (
        "app.engine.service_combat_movement",
        "CombatMovementSurface",
        "resolve_disengage",
    ),
    "class_features.hide": ("app.engine.class_features", "", "try_hide_in_combat"),
}


def resolver_symbol_importable(spec: str) -> str | None:
    """Return error string when ``spec`` does not resolve under app.engine."""
    spec = spec.strip()
    if not spec:
        return "empty resolver"
    override = _RESOLVER_OVERRIDES.get(spec)
    if override:
        module_path, class_name, attr = override
        try:
            mod = importlib.import_module(module_path)
        except ImportError as exc:
            return f"{spec}: {exc}"
        if class_name:
            cls = getattr(mod, class_name, None)
            if cls is None or not hasattr(cls, attr):
                return f"{spec}: missing {class_name}.{attr}"
        elif not hasattr(mod, attr):
            return f"{spec}: missing {attr!r} on {module_path}"
        return None
    parts = spec.split(".")
    if len(parts) == 1:
        module_path = f"app.engine.{parts[0]}"
        try:
            importlib.import_module(module_path)
        except ImportError as exc:
            return f"{spec}: {exc}"
        return None
    if len(parts) == 2:
        module_path = f"app.engine.{parts[0]}"
        attr = parts[1]
        try:
            mod = importlib.import_module(module_path)
        except ImportError as exc:
            return f"{spec}: {exc}"
        if not hasattr(mod, attr):
            return f"{spec}: missing attribute {attr!r} on {module_path}"
        return None
    # module.submodule.func
    module_path = f"app.engine.{'.'.join(parts[:-1])}"
    attr = parts[-1]
    try:
        mod = importlib.import_module(module_path)
    except ImportError as exc:
        return f"{spec}: {exc}"
    if not hasattr(mod, attr):
        return f"{spec}: missing attribute {attr!r} on {module_path}"
    return None


def _monster_template_keys(monster_hooks: dict[str, Any]) -> set[str]:
    templates = monster_hooks.get("monster_templates")
    if not isinstance(templates, dict):
        return set()
    return set(templates.keys())


def validate_hook_foreign_keys() -> list[str]:
    errors: list[str] = []
    ch1 = _load("srd51_chapter_one_hooks.json")
    monsters = _load("srd51_monster_hooks.json")
    classes = _load("srd51_class_hooks.json")
    races = _load("srd51_race_hooks.json")
    skills = _load("srd51_skill_hooks.json")
    equipment = _load("srd51_equipment_hooks.json")

    from app.engine.encounters import MONSTERS

    monster_pin_keys = _monster_template_keys(monsters)
    without_pin = set(monsters.get("engine_keys_without_pin") or ())
    allowed_monster_keys = monster_pin_keys | without_pin | set(MONSTERS.keys())

    for key in ch1.get("p0_bandit_monsters") or []:
        if key not in allowed_monster_keys:
            errors.append(f"chapter_one p0_bandit_monsters: unknown monster key {key!r}")

    layer_p0 = monsters.get("chapter_one_p0_bandit_monsters")
    if list(layer_p0 or []) != list(ch1.get("p0_bandit_monsters") or []):
        errors.append("monster_hooks chapter_one_p0_bandit_monsters != srd51_chapter_one_hooks")

    class_index = set((classes.get("classes") or {}).keys())
    for key in ch1.get("mvp_classes") or []:
        if key not in class_index:
            errors.append(f"chapter_one mvp_classes: missing class pin {key!r}")
    if set(classes.get("chapter_one_mvp_classes") or []) != set(ch1.get("mvp_classes") or []):
        errors.append("class_hooks chapter_one_mvp_classes != chapter_one hooks")

    race_index = set((races.get("races") or {}).keys())
    for key in ch1.get("mvp_races") or []:
        if key not in race_index:
            errors.append(f"chapter_one mvp_races: missing race pin {key!r}")
    if set(races.get("chapter_one_mvp_races") or []) != set(ch1.get("mvp_races") or []):
        errors.append("race_hooks chapter_one_mvp_races != chapter_one hooks")

    skill_by_engine_name = {
        str(row.get("engine_skill_name")): slug
        for slug, row in (skills.get("skills") or {}).items()
        if isinstance(row, dict)
    }
    camp = ch1.get("bandit_camp") or {}
    stealth = camp.get("stealth_skill")
    if stealth and stealth not in skill_by_engine_name:
        errors.append(f"bandit_camp stealth_skill {stealth!r} not in skill hooks")
    for social in camp.get("social_skills") or []:
        if social not in skill_by_engine_name:
            errors.append(f"bandit_camp social_skill {social!r} not in skill hooks")

    skill_camp = skills.get("chapter_one_bandit_camp") or {}
    for field in ("stealth_skill", "stealth_dc", "social_skills", "social_dc", "social_dc_alerted_bonus"):
        if skill_camp.get(field) != camp.get(field):
            errors.append(f"skill_hooks chapter_one_bandit_camp.{field} != chapter_one bandit_camp")
            break

    pot = ch1.get("healing_potion") or {}
    pin = str(pot.get("pin_equipment_index") or "")
    eq_ch1 = (equipment.get("chapter_one_equipment_hooks") or {}).get("healing_potion")
    if pin and eq_ch1 and pin != eq_ch1:
        errors.append(f"healing_potion pin {pin!r} != equipment chapter_one hook {eq_ch1!r}")
    if pin and not eq_ch1:
        errors.append(f"healing_potion pin {pin!r} missing equipment chapter_one_equipment_hooks row")

    captain = ch1.get("bandit_captain_combat") or {}
    for template_key in (
        captain.get("full_template_key"),
        captain.get("underlevel_template_key"),
    ):
        if template_key and template_key not in MONSTERS:
            errors.append(f"bandit_captain_combat template {template_key!r} missing from MONSTERS")

    from app.engine.chapter_one_srd_data import (
        CHAPTER_ONE_P1_MODELED_SPELL_KEYS,
        CHAPTER_ONE_P1_SPINE_MONSTER_KEYS,
        CHAPTER_ONE_P2_SCENE_MODELED_SPELL_KEYS,
        CHAPTER_ONE_PLAYER_FACING_MODELED_SPELL_KEYS,
    )

    spell_hooks = _load("srd51_spell_hooks.json")
    spell_rows = spell_hooks.get("spells") or {}
    layer_spell_names = {
        str(row.get("engine_spell_name") or row.get("pin_name") or slug)
        for slug, row in spell_rows.items()
        if isinstance(row, dict)
    }
    for name in CHAPTER_ONE_PLAYER_FACING_MODELED_SPELL_KEYS:
        if name not in layer_spell_names:
            errors.append(f"spell_hooks missing chapter_one player-facing spell {name!r}")
    expected_count = len(CHAPTER_ONE_PLAYER_FACING_MODELED_SPELL_KEYS)
    if int(spell_hooks.get("chapter_one_spell_count") or -1) != expected_count:
        errors.append(
            f"spell_hooks chapter_one_spell_count != {expected_count} player-facing modeled spells"
        )
    spine_names = {
        str(row.get("engine_spell_name"))
        for row in spell_rows.values()
        if isinstance(row, dict) and row.get("journey_hook") == "chapter_one_spine"
    }
    scene_names = {
        str(row.get("engine_spell_name"))
        for row in spell_rows.values()
        if isinstance(row, dict) and row.get("journey_hook") == "chapter_one_scene"
    }
    if spine_names != set(CHAPTER_ONE_P1_MODELED_SPELL_KEYS):
        errors.append("spell_hooks chapter_one_spine tier != CHAPTER_ONE_P1_MODELED_SPELL_KEYS")
    if scene_names != set(CHAPTER_ONE_P2_SCENE_MODELED_SPELL_KEYS):
        errors.append("spell_hooks chapter_one_scene tier != CHAPTER_ONE_P2_SCENE_MODELED_SPELL_KEYS")

    for key in CHAPTER_ONE_P1_SPINE_MONSTER_KEYS:
        if key not in MONSTERS:
            errors.append(f"chapter_one P1 spine monster {key!r} missing from MONSTERS")

    combat_camp = _load("srd51_combat_hooks.json").get("chapter_one_bandit_camp") or {}
    if combat_camp.get("stealth_skill") != camp.get("stealth_skill"):
        errors.append("combat_hooks chapter_one_bandit_camp.stealth_skill != chapter_one bandit_camp")

    spellcast = _load("srd51_spellcasting_hooks.json").get("chapter_one_spellcasting") or {}
    from app.engine.chapter_one_srd_data import CHAPTER_ONE_P0_SPELLCASTING_CLASS_KEYS

    hook_casters = frozenset(str(c).casefold() for c in (spellcast.get("mvp_spellcaster_classes") or []))
    if hook_casters != CHAPTER_ONE_P0_SPELLCASTING_CLASS_KEYS:
        errors.append(
            "spellcasting_hooks mvp_spellcaster_classes != chapter_one_srd_data P0 spellcasting classes"
        )

    return errors


def validate_modeled_resolvers() -> list[str]:
    errors: list[str] = []
    for name in ("srd51_combat_hooks.json", "srd51_spellcasting_hooks.json"):
        artifact = _load(name)
        for hook_id, resolver in _modeled_resolvers(artifact):
            fault = resolver_symbol_importable(resolver)
            if fault:
                errors.append(f"{name} {hook_id}: {fault}")
    return errors


def _normalize_jsonable(obj: Any) -> Any:
    if isinstance(obj, dict):
        return {str(k): _normalize_jsonable(v) for k, v in sorted(obj.items(), key=lambda kv: str(kv[0]))}
    if isinstance(obj, (list, tuple)):
        return [_normalize_jsonable(v) for v in obj]
    return obj


def validate_extractor_parity() -> list[str]:
    """ENGINE_MODELED dicts in extract scripts must match checked-in JSON."""
    errors: list[str] = []
    import importlib.util

    pairs = (
        ("scripts/extract_srd51_combat_layer.py", "ENGINE_MODELED_COMBAT_ACTIONS", "srd51_combat_hooks.json", "engine_modeled_combat_actions"),
        (
            "scripts/extract_srd51_spellcasting_layer.py",
            "ENGINE_MODELED_CAST_PIPELINE",
            "srd51_spellcasting_hooks.json",
            "engine_modeled_cast_pipeline",
        ),
    )
    for script_rel, const_name, artifact_name, json_key in pairs:
        script_path = REPO / script_rel
        spec = importlib.util.spec_from_file_location("extract_mod", script_path)
        mod = importlib.util.module_from_spec(spec)
        assert spec.loader is not None
        spec.loader.exec_module(mod)
        expected = getattr(mod, const_name)
        artifact = _load(artifact_name)
        on_disk = artifact.get(json_key)
        if _normalize_jsonable(expected) != _normalize_jsonable(on_disk):
            errors.append(f"{script_rel} {const_name} != {artifact_name} {json_key}")
    return errors


def validate_all() -> list[str]:
    errors: list[str] = []
    for name in HOOK_ARTIFACT_NAMES:
        path = SRD / name
        if not path.is_file():
            errors.append(f"missing hook artifact: {name}")
    errors.extend(validate_hook_foreign_keys())
    errors.extend(validate_modeled_resolvers())
    errors.extend(validate_extractor_parity())
    return errors


def main() -> int:
    errors = validate_all()
    if errors:
        for line in errors:
            print(line, file=sys.stderr)
        return 1
    print("srd hook graph: OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())