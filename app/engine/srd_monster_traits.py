"""Monster combat facts from pinned 5e-bits monster rows (generic resolver).

``MONSTERS`` in ``encounters.py`` remains the authoritative template for
Chapter One fights (house HP/XP where documented). Pin facts validate and
supplement ranged profiles, resist lines, and future trait wiring.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from functools import lru_cache

from .srd_catalog import pinned_rows

_REACH_FT = re.compile(r"reach\s+(\d+)\s*ft", re.IGNORECASE)
_RANGE_FT = re.compile(r"range\s+(\d+)\s*/\s*(\d+)\s*ft", re.IGNORECASE)
_DAMAGE_EXPR = re.compile(r"^(\d+d\d+)(?:\s*\+\s*(\d+))?$", re.IGNORECASE)

# Engine template keys that are house variants without a direct pin row.
_ENGINE_KEYS_WITHOUT_PIN: frozenset[str] = frozenset({"bandit_captain_alerted", "bell_warden"})

_ENGINE_MONSTER_TO_PIN: dict[str, str] = {
    "animated_armor": "animated-armor",
    "bandit_captain": "bandit-captain",
    "giant_spider": "giant-spider",
    "dire_wolf": "dire-wolf",
}


def _monster_pin_index(engine_key: str) -> str | None:
    key = str(engine_key or "").strip().casefold()
    if key in _ENGINE_KEYS_WITHOUT_PIN:
        return None
    return _ENGINE_MONSTER_TO_PIN.get(key, key)


@dataclass(frozen=True)
class MonsterActionSpec:
    name: str
    attack_bonus: int | None
    damage_dice: str
    damage_bonus: int
    damage_type: str | None
    reach_ft: int = 5
    normal_range_ft: int = 0
    long_range_ft: int = 0
    classification: str = "pin_action"


@dataclass(frozen=True)
class MonsterCombatFacts:
    """Pin-derived combat snapshot; not a full stat block."""

    engine_key: str
    pin_index: str | None
    armor_class: int | None
    hit_points: int | None
    xp: int | None
    challenge_rating: float | None
    speed_ft: int | None
    primary_melee: MonsterActionSpec | None
    primary_ranged: MonsterActionSpec | None
    damage_vulnerabilities: tuple[str, ...] = ()
    damage_resistances: tuple[str, ...] = ()
    damage_immunities: tuple[str, ...] = ()
    condition_immunities: tuple[str, ...] = ()
    special_ability_names: tuple[str, ...] = ()


@dataclass(frozen=True)
class MonsterPinCoverageReport:
    engine_template_count: int
    pin_row_match_count: int
    house_without_pin: int
    pin_with_primary_melee: int
    pin_with_primary_ranged: int
    pin_with_damage_resistance_or_immunity: int


def _monsters_by_index() -> dict[str, dict]:
    return {str(row.get("index") or ""): row for row in pinned_rows("monsters")}


def _scalar_ac(armor_class: object) -> int | None:
    if isinstance(armor_class, (int, float)):
        return int(armor_class)
    if isinstance(armor_class, list):
        for item in armor_class:
            if isinstance(item, dict) and item.get("value") is not None:
                return int(item["value"])
    return None


def _parse_damage_dice_expr(expr: str) -> tuple[str, int]:
    cleaned = str(expr or "").strip().replace(" ", "")
    m = _DAMAGE_EXPR.match(cleaned)
    if not m:
        return cleaned, 0
    bonus = int(m.group(2) or 0)
    return m.group(1).lower(), bonus


def _damage_type_index(damage_row: dict) -> str | None:
    dtype = damage_row.get("damage_type")
    if isinstance(dtype, dict) and dtype.get("index"):
        return str(dtype["index"]).casefold()
    return None


def _action_is_ranged(desc: str, name: str) -> bool:
    blob = f"{name} {desc}".casefold()
    if "ranged weapon attack" in blob:
        return True
    if _RANGE_FT.search(desc or ""):
        return True
    return False


def _parse_action(action: dict) -> MonsterActionSpec | None:
    if not isinstance(action, dict):
        return None
    name = str(action.get("name") or "").strip()
    if not name:
        return None
    desc = str(action.get("desc") or "")
    damage_rows = action.get("damage")
    if not isinstance(damage_rows, list) or not damage_rows:
        return None
    row = damage_rows[0]
    if not isinstance(row, dict):
        return None
    dice, bonus = _parse_damage_dice_expr(str(row.get("damage_dice") or ""))
    if not dice:
        return None
    reach = 5
    m_reach = _REACH_FT.search(desc)
    if m_reach:
        reach = int(m_reach.group(1))
    normal_range = 0
    long_range = 0
    m_range = _RANGE_FT.search(desc)
    if m_range:
        normal_range = int(m_range.group(1))
        long_range = int(m_range.group(2))
    attack_bonus = action.get("attack_bonus")
    ab = int(attack_bonus) if attack_bonus is not None else None
    return MonsterActionSpec(
        name=name,
        attack_bonus=ab,
        damage_dice=dice,
        damage_bonus=bonus,
        damage_type=_damage_type_index(row),
        reach_ft=reach,
        normal_range_ft=normal_range,
        long_range_ft=long_range,
        classification="pin_ranged" if _action_is_ranged(desc, name) else "pin_melee",
    )


def _pick_actions(row: dict) -> tuple[MonsterActionSpec | None, MonsterActionSpec | None]:
    actions = row.get("actions")
    if not isinstance(actions, list):
        return None, None
    parsed: list[MonsterActionSpec] = []
    for act in actions:
        spec = _parse_action(act)
        if spec is not None:
            parsed.append(spec)
    if not parsed:
        return None, None
    melee: MonsterActionSpec | None = None
    ranged: MonsterActionSpec | None = None
    for spec in parsed:
        if spec.normal_range_ft or spec.classification == "pin_ranged":
            if ranged is None:
                ranged = spec
        elif melee is None:
            melee = spec
    if melee is None and parsed:
        melee = parsed[0]
    return melee, ranged


def _tuple_str_list(values: object) -> tuple[str, ...]:
    if not isinstance(values, list):
        return ()
    out: list[str] = []
    for item in values:
        if isinstance(item, str) and item.strip():
            out.append(item.strip().casefold())
        elif isinstance(item, dict) and item.get("index"):
            out.append(str(item["index"]).casefold())
    return tuple(out)


def _special_ability_names(row: dict) -> tuple[str, ...]:
    block = row.get("special_abilities")
    if not isinstance(block, list):
        return ()
    names: list[str] = []
    for item in block:
        if isinstance(item, dict) and item.get("name"):
            names.append(str(item["name"]))
    return tuple(names)


def _pin_speed_ft(row: dict) -> int | None:
    speed = row.get("speed")
    if isinstance(speed, dict):
        walk = speed.get("walk")
        if isinstance(walk, str) and walk.strip().isdigit():
            return int(walk.strip())
        if isinstance(walk, int):
            return walk
    if isinstance(speed, str):
        head = speed.strip().split()[0]
        if head.isdigit():
            return int(head)
    return None


_ABILITY_SCORE_KEYS = (
    "strength",
    "dexterity",
    "constitution",
    "intelligence",
    "wisdom",
    "charisma",
)


def _ability_mod(score: object) -> int | None:
    try:
        value = int(score)
    except (TypeError, ValueError):
        return None
    return (value - 10) // 2


def monster_ability_modifiers_from_pin(engine_key: str) -> dict[str, int] | None:
    """Pin-derived ability modifiers for monster saves (engine keys with pin rows)."""
    key = str(engine_key or "").strip().casefold()
    pin_index = _monster_pin_index(key)
    if not key or pin_index is None:
        return None
    row = _monsters_by_index().get(pin_index)
    if row is None:
        return None
    mods: dict[str, int] = {}
    for ability in _ABILITY_SCORE_KEYS:
        mod = _ability_mod(row.get(ability))
        if mod is not None:
            mods[ability] = mod
    return mods or None


def resolve_monster_combat_facts_from_pin(engine_key: str) -> MonsterCombatFacts | None:
    """Return pin combat facts for an engine ``MONSTERS`` key when a row exists."""
    key = str(engine_key or "").strip().casefold()
    pin_index = _monster_pin_index(key)
    if not key or pin_index is None:
        return None
    row = _monsters_by_index().get(pin_index)
    if row is None:
        return None
    melee, ranged = _pick_actions(row)
    hp = row.get("hit_points")
    if hp is None and row.get("hit_points_roll"):
        hp = row.get("hit_points_roll")
    try:
        hp_int = int(hp) if hp is not None else None
    except (TypeError, ValueError):
        hp_int = None
    cr = row.get("challenge_rating")
    try:
        cr_f = float(cr) if cr is not None else None
    except (TypeError, ValueError):
        cr_f = None
    xp = row.get("xp")
    try:
        xp_i = int(xp) if xp is not None else None
    except (TypeError, ValueError):
        xp_i = None
    return MonsterCombatFacts(
        engine_key=key,
        pin_index=pin_index,
        armor_class=_scalar_ac(row.get("armor_class")),
        hit_points=hp_int,
        xp=xp_i,
        challenge_rating=cr_f,
        speed_ft=_pin_speed_ft(row),
        primary_melee=melee,
        primary_ranged=ranged,
        damage_vulnerabilities=_tuple_str_list(row.get("damage_vulnerabilities")),
        damage_resistances=_tuple_str_list(row.get("damage_resistances")),
        damage_immunities=_tuple_str_list(row.get("damage_immunities")),
        condition_immunities=_tuple_str_list(row.get("condition_immunities")),
        special_ability_names=_special_ability_names(row),
    )


def resolve_monster_ranged_shot_from_pin(
    engine_key: str,
    *,
    action_name_substring: str = "",
) -> dict | None:
    """Dict shape compatible with ``srd_bandit_attacks`` crossbow payload."""
    facts = resolve_monster_combat_facts_from_pin(engine_key)
    if facts is None:
        return None
    shot = facts.primary_ranged
    if shot is None:
        return None
    if action_name_substring:
        needle = action_name_substring.casefold()
        if needle not in shot.name.casefold():
            return None
    return {
        "name": shot.name,
        "attack_bonus": shot.attack_bonus,
        "damage_dice": shot.damage_dice,
        "damage_bonus": shot.damage_bonus,
        "damage_type": shot.damage_type or "",
        "normal_range_ft": shot.normal_range_ft,
        "long_range_ft": shot.long_range_ft,
        "reach_ft": shot.reach_ft,
        "source": "pin",
    }


def resolve_monster_melee_strike_from_pin(engine_key: str) -> dict | None:
    facts = resolve_monster_combat_facts_from_pin(engine_key)
    if facts is None or facts.primary_melee is None:
        return None
    hit = facts.primary_melee
    return {
        "name": hit.name,
        "attack_bonus": hit.attack_bonus,
        "damage_dice": hit.damage_dice,
        "damage_bonus": hit.damage_bonus,
        "damage_type": hit.damage_type or "",
        "reach_ft": hit.reach_ft,
        "source": "pin",
    }


@lru_cache(maxsize=1)
def compute_monster_pin_coverage() -> MonsterPinCoverageReport:
    from .encounters import MONSTERS

    pin_match = 0
    house = 0
    melee = 0
    ranged = 0
    resist = 0
    for key in MONSTERS:
        if key in _ENGINE_KEYS_WITHOUT_PIN:
            house += 1
            continue
        facts = resolve_monster_combat_facts_from_pin(key)
        if facts is None:
            house += 1
            continue
        pin_match += 1
        if facts.primary_melee is not None:
            melee += 1
        if facts.primary_ranged is not None:
            ranged += 1
        if facts.damage_resistances or facts.damage_immunities or facts.damage_vulnerabilities:
            resist += 1
    return MonsterPinCoverageReport(
        engine_template_count=len(MONSTERS),
        pin_row_match_count=pin_match,
        house_without_pin=house,
        pin_with_primary_melee=melee,
        pin_with_primary_ranged=ranged,
        pin_with_damage_resistance_or_immunity=resist,
    )