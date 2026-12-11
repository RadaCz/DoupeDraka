"""Weapon and armor facts from pinned 5e-bits equipment rows."""

from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache

from .srd_catalog import pinned_rows

# Engine ``WeaponDefinition.key`` → pin ``index``.
_ENGINE_WEAPON_TO_PIN: dict[str, str] = {
    "light_crossbow": "crossbow-light",
    "heavy_crossbow": "crossbow-heavy",
    "hand_crossbow": "crossbow-hand",
}

_ENGINE_ARMOR_TO_PIN: dict[str, str] = {
    "leather_armor": "leather-armor",
    "studded_leather": "studded-leather",
    "scale_mail": "scale-mail",
    "chain_mail": "chain-mail",
}

_FINESSE = frozenset({"finesse"})
_LIGHT = frozenset({"light"})


@dataclass(frozen=True)
class WeaponFactSpec:
    pin_index: str
    name: str
    damage_dice: str
    damage_type: str
    weapon_category: str
    properties: tuple[str, ...] = ()
    normal_range_ft: int = 5
    long_range_ft: int = 5
    weapon_range: str = "Melee"
    classification: str = "pin_weapon"


@dataclass(frozen=True)
class ArmorFactSpec:
    pin_index: str
    name: str
    category: str
    base_ac: int
    dex_bonus: bool
    max_dex_bonus: int | None
    strength_requirement: int
    stealth_disadvantage: bool
    classification: str = "pin_armor"


@dataclass(frozen=True)
class EquipmentPinCoverageReport:
    pin_equipment_rows: int
    engine_weapon_defs: int
    engine_armor_defs: int
    weapons_with_pin_facts: int
    armors_with_pin_facts: int
    pin_weapons_unmapped_engine: int


def _equipment_by_index() -> dict[str, dict]:
    return {str(row.get("index") or ""): row for row in pinned_rows("equipment")}


def _weapon_pin_index(engine_or_pin_key: str) -> str:
    key = str(engine_or_pin_key or "").strip().casefold().replace(" ", "_")
    return _ENGINE_WEAPON_TO_PIN.get(key, key.replace("_", "-"))


def _armor_pin_index(engine_key: str) -> str:
    key = str(engine_key or "").strip().casefold()
    return _ENGINE_ARMOR_TO_PIN.get(key, key.replace("_", "-"))


def _prop_indexes(row: dict) -> tuple[str, ...]:
    props = row.get("properties")
    if not isinstance(props, list):
        return ()
    out: list[str] = []
    for item in props:
        if isinstance(item, dict) and item.get("index"):
            out.append(str(item["index"]).casefold())
    return tuple(out)


def resolve_weapon_from_pin(name_or_index: str) -> WeaponFactSpec | None:
    """Resolve weapon stats from pin equipment (engine key or pin index)."""
    pin_index = _weapon_pin_index(name_or_index)
    row = _equipment_by_index().get(pin_index)
    if row is None:
        return None
    damage = row.get("damage")
    if not isinstance(damage, dict):
        return None
    dice = str(damage.get("damage_dice") or "").strip().lower()
    if not dice:
        return None
    dtype = damage.get("damage_type")
    damage_type = "bludgeoning"
    if isinstance(dtype, dict) and dtype.get("index"):
        damage_type = str(dtype["index"]).casefold()
    weapon_cat = str(row.get("weapon_category") or "").casefold()
    if not weapon_cat:
        cat = row.get("equipment_category")
        if isinstance(cat, dict):
            weapon_cat = str(cat.get("index") or "").casefold()
    weapon_range = str(row.get("weapon_range") or "Melee")
    normal = 5
    long = 5
    rng = row.get("range")
    if isinstance(rng, dict):
        if rng.get("normal") is not None:
            normal = int(rng["normal"])
        if rng.get("long") is not None:
            long = int(rng["long"])
    return WeaponFactSpec(
        pin_index=pin_index,
        name=str(row.get("name") or pin_index),
        damage_dice=dice,
        damage_type=damage_type,
        weapon_category=weapon_cat,
        properties=_prop_indexes(row),
        normal_range_ft=normal,
        long_range_ft=long,
        weapon_range=weapon_range,
    )


def resolve_armor_from_pin(name_or_index: str) -> ArmorFactSpec | None:
    pin_index = _armor_pin_index(name_or_index)
    row = _equipment_by_index().get(pin_index)
    if row is None:
        return None
    ac = row.get("armor_class")
    if not isinstance(ac, dict) or ac.get("base") is None:
        return None
    base = int(ac["base"])
    dex_bonus = bool(ac.get("dex_bonus"))
    max_dex = ac.get("max_bonus")
    max_dex_i = int(max_dex) if max_dex is not None else None
    armor_cat = str(row.get("armor_category") or row.get("equipment_category") or "")
    if isinstance(row.get("equipment_category"), dict):
        armor_cat = str(row["equipment_category"].get("index") or armor_cat)
    armor_cat = armor_cat.casefold().replace(" ", "_")
    if "shield" in pin_index:
        category = "shield"
    elif "heavy" in armor_cat:
        category = "heavy"
    elif "medium" in armor_cat:
        category = "medium"
    else:
        category = "light"
    str_min = row.get("str_minimum")
    try:
        str_req = int(str_min) if str_min is not None else 0
    except (TypeError, ValueError):
        str_req = 0
    return ArmorFactSpec(
        pin_index=pin_index,
        name=str(row.get("name") or pin_index),
        category=category,
        base_ac=base,
        dex_bonus=dex_bonus,
        max_dex_bonus=max_dex_i,
        strength_requirement=str_req,
        stealth_disadvantage=bool(row.get("stealth_disadvantage")),
    )


def weapon_is_finesse_from_pin(engine_weapon_key: str) -> bool | None:
    facts = resolve_weapon_from_pin(engine_weapon_key)
    if facts is None:
        return None
    return bool(_FINESSE.intersection(facts.properties))


def weapon_is_light_from_pin(engine_weapon_key: str) -> bool | None:
    facts = resolve_weapon_from_pin(engine_weapon_key)
    if facts is None:
        return None
    return bool(_LIGHT.intersection(facts.properties))


@lru_cache(maxsize=1)
def compute_equipment_pin_coverage() -> EquipmentPinCoverageReport:
    from .equipment import ARMORS, SHIELD_KEY, WEAPONS

    pin = _equipment_by_index()
    weapons_hit = 0
    for key in WEAPONS:
        if key == "unarmed":
            continue
        if resolve_weapon_from_pin(key) is not None:
            weapons_hit += 1
    armors_hit = 0
    for key in ARMORS:
        if key == SHIELD_KEY:
            if resolve_armor_from_pin("shield") is not None:
                armors_hit += 1
            continue
        if resolve_armor_from_pin(key) is not None:
            armors_hit += 1
    pin_weapon_rows = sum(
        1
        for row in pin.values()
        if isinstance(row.get("damage"), dict) and row.get("damage", {}).get("damage_dice")
    )
    mapped_pin = {
        resolve_weapon_from_pin(idx).pin_index
        for idx in WEAPONS
        if idx != "unarmed" and resolve_weapon_from_pin(idx) is not None
    }
    unmapped = pin_weapon_rows - len(mapped_pin)
    armor_defs = len([k for k in ARMORS if k != SHIELD_KEY]) + 1
    return EquipmentPinCoverageReport(
        pin_equipment_rows=len(pin),
        engine_weapon_defs=len(WEAPONS) - 1,
        engine_armor_defs=armor_defs,
        weapons_with_pin_facts=weapons_hit,
        armors_with_pin_facts=armors_hit,
        pin_weapons_unmapped_engine=max(0, unmapped),
    )