"""Spell effect tuples derived from the pinned SRD spell JSON (5e-bits 2014).

``resolve_modeled_spell_effect`` / ``srd_spell_effect_tuple`` are the only
resolution path. ``MODELED_SPELL_EFFECTS`` is a baseline registry (membership
+ reference API) built from pin data plus ``MANUAL_SPELL_EFFECT_OVERRIDES`` for
spells absent from the pin. Unmapped riders live in ``SPELL_UNMAPPED_RIDERS``.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from functools import lru_cache
from typing import Any

from .srd_catalog import srd_spell

# (kind, dice, save_ability, save_on_success) — same contract as MODELED_SPELL_EFFECTS
ModeledTuple = tuple[str, str, str | None, str | None]

_DICE_AT_LEVEL = re.compile(r"^(\d+)d(\d+)(?:\s*\+\s*(\d+))?$")
_MULTI_ATTACK_DESC = re.compile(
    r"spell attack for each|ranged spell attack for each|three rays",
    re.IGNORECASE,
)
_SAVE_THROW_DESC = re.compile(
    r"must make a (?P<ability>[a-z]+) saving throw",
    re.IGNORECASE,
)
_ABILITY_WORD_TO_NAME: dict[str, str] = {
    "strength": "strength",
    "dexterity": "dexterity",
    "constitution": "constitution",
    "intelligence": "intelligence",
    "wisdom": "wisdom",
    "charisma": "charisma",
}

COMBAT_EFFECT_KINDS = frozenset(
    {"spell_attack", "multi_attack", "auto_damage", "save_damage", "sleep"}
)

# 5e-bits ability score indexes on spell ``dc.dc_type``.
_ABILITY_INDEX_TO_NAME: dict[str, str] = {
    "str": "strength",
    "dex": "dexterity",
    "con": "constitution",
    "int": "intelligence",
    "wis": "wisdom",
    "cha": "charisma",
}

# Index → engine kind + dice/buff key (pin fields alone are insufficient).
_INDEX_UTILITY_KIND: dict[str, ModeledTuple] = {
    "guidance": ("guidance", "1d4", None, None),
    "spare-the-dying": ("spare_dying", "", None, None),
    "light": ("light", "", None, None),
    "mage-hand": ("mage_hand", "", None, None),
    "mage-armor": ("mage_armor", "", None, None),
    "shield": ("reaction_shield", "", None, None),
    "misty-step": ("teleport", "30", None, None),
}

_CONCENTRATION_BUFF_INDEX: dict[str, str] = {
    "bless": "bless",
    "shield-of-faith": "shield_of_faith",
    "invisibility": "invisible",
}

# Pin gap: warlock L3 — not in pinned ``srd51_spells.json`` (reference-only class).
MANUAL_SPELL_EFFECT_OVERRIDES: dict[str, ModeledTuple] = {
    "Hunger of Hadar": ("save_damage", "2d6", "dexterity", "none"),
}

# Engine spells with a modeled effect (Chapter One + MVP lists). Baseline tuples come from the pin.
ENGINE_MODELED_SPELL_NAMES: tuple[str, ...] = (
    "Bless",
    "Shield of Faith",
    "Mage Armor",
    "Shield",
    "Burning Hands",
    "Cure Wounds",
    "Eldritch Blast",
    "Fire Bolt",
    "Healing Word",
    "Magic Missile",
    "Misty Step",
    "Invisibility",
    "Scorching Ray",
    "Sacred Flame",
    "Vicious Mockery",
    "Fireball",
    "Lightning Bolt",
    "Call Lightning",
    "Mass Healing Word",
    "Prayer of Healing",
    "Aid",
    "Hunger of Hadar",
    "Guiding Bolt",
    "Inflict Wounds",
    "Thunderwave",
    "Sleep",
    "Guidance",
    "Spare the Dying",
    "Light",
    "Mage Hand",
    "Acid Splash",
    "Chill Touch",
    "Poison Spray",
    "Ray of Frost",
    "Shocking Grasp",
)


@dataclass(frozen=True)
class SrdSpellEffect:
    kind: str
    dice: str
    save_ability: str | None = None
    save_on_success: str | None = None
    damage_type_index: str | None = None
    classification: str = "pin"


# Backward-compatible alias
SrdCombatEffect = SrdSpellEffect


def _spell_index(spell: dict) -> str:
    return str(spell.get("index") or "").strip().casefold()


def _damage_row(spell: dict) -> dict | None:
    damage = spell.get("damage")
    if not isinstance(damage, list) or not damage:
        return None
    row = damage[0]
    return row if isinstance(row, dict) else None


def _heal_at_slot(spell: dict) -> dict[str, Any] | None:
    heal = spell.get("heal_at_slot_level")
    if isinstance(heal, dict) and heal:
        return heal
    return None


def _pick_cantrip_dice(at_character_level: dict, caster_level: int) -> str | None:
    if not at_character_level:
        return None
    tiers = sorted(int(k) for k in at_character_level if str(k).isdigit())
    if not tiers:
        return None
    chosen = tiers[0]
    for tier in tiers:
        if caster_level >= tier:
            chosen = tier
    return str(at_character_level.get(str(chosen)) or at_character_level.get(chosen) or "").strip() or None


def _base_cantrip_damage_dice(row: dict) -> str | None:
    """Lowest-tier cantrip dice — combat resolver scales by character level."""
    at_char = row.get("damage_at_character_level") or {}
    if not at_char:
        return None
    tiers = sorted(int(k) for k in at_char if str(k).isdigit())
    if not tiers:
        return None
    expr = at_char.get(str(tiers[0]))
    return str(expr).strip() if expr else None


def _base_slot_damage_dice(row: dict, spell_level: int) -> str | None:
    """Dice at the spell's native slot level — combat resolver adds upcast separately."""
    at_slot = row.get("damage_at_slot_level") or {}
    if not at_slot:
        return None
    base = max(1, int(spell_level or 1))
    return _pick_slot_dice(at_slot, base)


def _pick_slot_dice(at_slot_level: dict, slot_level: int) -> str | None:
    if not at_slot_level:
        return None
    key = str(max(1, slot_level))
    expr = at_slot_level.get(key)
    if expr is None:
        tiers = sorted(int(k) for k in at_slot_level if str(k).isdigit())
        chosen = tiers[0] if tiers else 1
        for tier in tiers:
            if tier <= slot_level:
                chosen = tier
        expr = at_slot_level.get(str(chosen))
    if not expr:
        return None
    return str(expr).strip()


def _normalize_dice(expr: str) -> str:
    return expr.replace(" ", "")


def _parse_heal_dice(expr: str) -> str:
    """Turn pin heal expressions like ``1d8 + MOD`` into engine dice ``1d8``."""
    cleaned = str(expr).strip()
    if not cleaned:
        return ""
    upper = cleaned.upper()
    if "+MOD" in upper or "+ MOD" in upper:
        cleaned = re.sub(r"\s*\+\s*MOD\s*", "", cleaned, flags=re.IGNORECASE).strip()
    return _normalize_dice(cleaned)


def _heal_table_kind(heal_table: dict) -> str:
    """Aid uses flat HP numbers; Cure Wounds uses dice expressions."""
    for raw in heal_table.values():
        text = str(raw).strip().lower()
        if "d" in text:
            return "heal"
    return "aid_hp"


def _damage_type_index(row: dict) -> str | None:
    dtype = row.get("damage_type")
    if isinstance(dtype, dict):
        idx = dtype.get("index")
        return str(idx).casefold() if idx else None
    return None


def _spell_save_from_desc(spell: dict) -> tuple[str | None, str | None]:
    """When pin omits ``dc``, parse common SRD save phrasing from ``desc``."""
    match = _SAVE_THROW_DESC.search(_desc_blob(spell))
    if not match:
        return None, None
    ability = _ABILITY_WORD_TO_NAME.get(match.group("ability").casefold())
    if not ability:
        return None, None
    blob = _desc_blob(spell).casefold()
    if "half as much damage on a successful" in blob or (
        "half as much" in blob and "successful" in blob
    ):
        on_success = "half"
    else:
        on_success = "none"
    return ability, on_success


def _spell_dc_save(spell: dict) -> tuple[str | None, str | None]:
    """Return (save_ability, save_on_success) from pin ``dc`` block."""
    dc = spell.get("dc")
    if not isinstance(dc, dict):
        return None, None
    dc_type = dc.get("dc_type")
    if not isinstance(dc_type, dict):
        return None, None
    idx = str(dc_type.get("index") or "").strip().casefold()
    ability = _ABILITY_INDEX_TO_NAME.get(idx)
    if not ability:
        return None, None
    success = str(dc.get("dc_success") or "").strip().casefold()
    if success == "half":
        on_success = "half"
    elif success == "none":
        on_success = "none"
    else:
        on_success = None
    return ability, on_success


def _is_sleep_spell(spell: dict) -> bool:
    idx = _spell_index(spell)
    if idx == "sleep":
        return True
    return str(spell.get("name") or "").strip().casefold() == "sleep"


def _desc_blob(spell: dict) -> str:
    desc = spell.get("desc")
    if isinstance(desc, list):
        return " ".join(str(part) for part in desc)
    if isinstance(desc, str):
        return desc
    return ""


def _classify_multi_attack(spell: dict, row: dict) -> SrdSpellEffect | None:
    if not _MULTI_ATTACK_DESC.search(_desc_blob(spell)):
        return None
    spell_native_level = int(spell.get("level") or 1)
    expr = _pick_slot_dice(row.get("damage_at_slot_level") or {}, spell_native_level)
    if not expr:
        return None
    return SrdSpellEffect(
        kind="multi_attack",
        dice=_normalize_dice(expr),
        damage_type_index=_damage_type_index(row),
        classification="pin_desc_multi_attack",
    )


def _classify_damage(
    spell: dict,
    row: dict,
    *,
    caster_level: int,
    slot_level: int | None,
) -> SrdSpellEffect | None:
    damage_type = _damage_type_index(row)
    spell_native_level = int(spell.get("level") or 0)
    attack_type = spell.get("attack_type")

    if attack_type in {"ranged", "melee"}:
        dice = _pick_cantrip_dice(row.get("damage_at_character_level") or {}, caster_level)
        if not dice:
            use_slot = slot_level if slot_level is not None else max(1, spell_native_level or 1)
            dice = _pick_slot_dice(row.get("damage_at_slot_level") or {}, use_slot)
        if not dice:
            return None
        return SrdSpellEffect(
            kind="spell_attack",
            dice=_normalize_dice(dice),
            damage_type_index=damage_type,
            classification="pin_attack_type",
        )

    if _is_sleep_spell(spell):
        use_slot = slot_level if slot_level is not None else max(1, spell_native_level or 1)
        expr = _pick_slot_dice(row.get("damage_at_slot_level") or {}, use_slot) or "5d8"
        return SrdSpellEffect(
            kind="sleep",
            dice=_normalize_dice(expr),
            damage_type_index=damage_type,
            classification="pin_sleep",
        )

    save_ability, save_on_success = _spell_dc_save(spell)
    if not save_ability:
        save_ability, save_on_success = _spell_save_from_desc(spell)
    if save_ability:
        expr = _base_slot_damage_dice(row, max(1, spell_native_level or 1))
        if not expr:
            expr = _base_cantrip_damage_dice(row)
        if not expr:
            return None
        return SrdSpellEffect(
            kind="save_damage",
            dice=_normalize_dice(expr),
            save_ability=save_ability,
            save_on_success=save_on_success,
            damage_type_index=damage_type,
            classification="pin_save_damage",
        )

    multi = _classify_multi_attack(spell, row)
    if multi is not None:
        return multi

    at_slot = row.get("damage_at_slot_level") or {}
    if at_slot:
        use_slot = slot_level if slot_level is not None else max(1, spell_native_level or 1)
        expr = _pick_slot_dice(at_slot, use_slot)
        if not expr:
            return None
        return SrdSpellEffect(
            kind="auto_damage",
            dice=_normalize_dice(expr),
            damage_type_index=damage_type,
            classification="pin_auto_damage",
        )

    return None


def _classify_heal(
    spell: dict,
    heal_table: dict,
    *,
    slot_level: int | None,
) -> SrdSpellEffect | None:
    spell_native_level = max(1, int(spell.get("level") or 1))
    use_slot = slot_level if slot_level is not None else spell_native_level
    raw = _pick_slot_dice(heal_table, use_slot)
    if not raw:
        return None
    kind = _heal_table_kind(heal_table)
    dice = _parse_heal_dice(raw) if kind == "heal" else str(raw).strip()
    if not dice:
        return None
    return SrdSpellEffect(
        kind=kind,
        dice=dice,
        classification="pin_heal_at_slot_level",
    )


def _classify_concentration(spell: dict) -> SrdSpellEffect | None:
    if not spell.get("concentration"):
        return None
    buff_key = _CONCENTRATION_BUFF_INDEX.get(_spell_index(spell))
    if not buff_key:
        return None
    return SrdSpellEffect(
        kind="concentration_buff",
        dice=buff_key,
        classification="pin_concentration_buff",
    )


def classify_srd_spell_effect(
    spell: dict,
    *,
    caster_level: int = 1,
    slot_level: int | None = None,
) -> SrdSpellEffect | None:
    """Classify one pin spell row into an engine effect shape."""
    idx = _spell_index(spell)
    if idx in _INDEX_UTILITY_KIND:
        kind, dice, save_a, save_s = _INDEX_UTILITY_KIND[idx]
        return SrdSpellEffect(
            kind=kind,
            dice=dice,
            save_ability=save_a,
            save_on_success=save_s,
            classification="pin_index_utility",
        )

    heal_table = _heal_at_slot(spell)
    if heal_table:
        healed = _classify_heal(spell, heal_table, slot_level=slot_level)
        if healed is not None:
            return healed

    conc = _classify_concentration(spell)
    if conc is not None:
        return conc

    row = _damage_row(spell)
    if row:
        return _classify_damage(
            spell,
            row,
            caster_level=caster_level,
            slot_level=slot_level,
        )

    return None


def srd_spell_effect(
    spell_name: str,
    *,
    caster_level: int = 1,
    slot_level: int | None = None,
) -> SrdSpellEffect | None:
    """Return a resolver spec from pin data, or None if not expressible."""
    spell = srd_spell(spell_name)
    if not spell:
        return None
    return classify_srd_spell_effect(
        spell,
        caster_level=caster_level,
        slot_level=slot_level,
    )


def srd_spell_effect_tuple(
    spell_name: str,
    *,
    caster_level: int = 1,
    slot_level: int | None = None,
) -> ModeledTuple | None:
    effect = srd_spell_effect(spell_name, caster_level=caster_level, slot_level=slot_level)
    if effect is not None:
        return (effect.kind, effect.dice, effect.save_ability, effect.save_on_success)
    return MANUAL_SPELL_EFFECT_OVERRIDES.get(spell_name)


def _baseline_spell_effect_tuple(spell_name: str) -> ModeledTuple | None:
    """Native-slot / tier-1 cantrip tuple for membership and reference checks."""
    spell = srd_spell(spell_name)
    if spell is not None:
        native_level = int(spell.get("level") or 0)
        if native_level > 0:
            return srd_spell_effect_tuple(
                spell_name,
                caster_level=max(1, native_level),
                slot_level=native_level,
            )
        return srd_spell_effect_tuple(spell_name, caster_level=1, slot_level=None)
    return MANUAL_SPELL_EFFECT_OVERRIDES.get(spell_name)


def _build_modeled_spell_effects_registry() -> dict[str, ModeledTuple]:
    registry: dict[str, ModeledTuple] = {}
    for name in ENGINE_MODELED_SPELL_NAMES:
        row = _baseline_spell_effect_tuple(name)
        if row is not None:
            registry[name] = row
    for name, row in MANUAL_SPELL_EFFECT_OVERRIDES.items():
        registry[name] = row
    return registry


MODELED_SPELL_EFFECTS: dict[str, ModeledTuple] = _build_modeled_spell_effects_registry()


def srd_combat_effect(
    spell_name: str,
    *,
    caster_level: int = 1,
    slot_level: int | None = None,
) -> SrdSpellEffect | None:
    effect = srd_spell_effect(spell_name, caster_level=caster_level, slot_level=slot_level)
    if effect is None or effect.kind not in COMBAT_EFFECT_KINDS:
        return None
    return effect


def srd_combat_effect_tuple(
    spell_name: str,
    *,
    caster_level: int = 1,
    slot_level: int | None = None,
) -> ModeledTuple | None:
    effect = srd_combat_effect(spell_name, caster_level=caster_level, slot_level=slot_level)
    if effect is None:
        return None
    return (effect.kind, effect.dice, effect.save_ability, effect.save_on_success)


def srd_spell_has_combat_effect(spell_name: str) -> bool:
    return srd_combat_effect(spell_name, caster_level=1, slot_level=1) is not None


@lru_cache(maxsize=1)
def srd_pin_combat_spell_names() -> frozenset[str]:
    from .srd_catalog import pinned_rows

    names: set[str] = set()
    for row in pinned_rows("spells"):
        name = str(row.get("name") or "").strip()
        if name and srd_spell_has_combat_effect(name):
            names.add(name)
    return frozenset(names)


def parse_auto_damage_dice(dice: str) -> tuple[int, str, int]:
    """Parse ``3d4+3`` into dart count, die sides (``d4``), and flat bonus."""
    m = _DICE_AT_LEVEL.match(dice.replace(" ", ""))
    if not m:
        return 1, dice, 0
    count = int(m.group(1))
    sides = m.group(2)
    flat = int(m.group(3) or 0)
    return count, f"1d{sides}", flat


@dataclass(frozen=True)
class SrdEffectCoverageReport:
    spell_count: int
    generic_tuple: int
    generic_combat_only: int
    engine_modeled_in_registry: int
    manual_override_only: int
    neither_mapped: int
    with_unmapped_riders: int


def compute_srd_effect_coverage() -> SrdEffectCoverageReport:
    """Count how pin spells map through the SRD resolver vs engine/manual gaps."""
    from .spells import SPELL_UNMAPPED_RIDERS

    from .srd_catalog import pinned_rows

    spell_count = 0
    generic_tuple = 0
    generic_combat = 0
    engine_modeled = 0
    manual_only = 0
    neither = 0
    riders = 0
    registry = MODELED_SPELL_EFFECTS

    for row in pinned_rows("spells"):
        name = str(row.get("name") or "").strip()
        if not name:
            continue
        spell_count += 1
        if name in SPELL_UNMAPPED_RIDERS:
            riders += 1

        pin_tuple = srd_spell_effect(
            name, caster_level=5, slot_level=3
        )
        if pin_tuple is not None:
            generic_tuple += 1
            if pin_tuple.kind in COMBAT_EFFECT_KINDS:
                generic_combat += 1
        if name in registry:
            engine_modeled += 1
        elif name in MANUAL_SPELL_EFFECT_OVERRIDES:
            manual_only += 1
        elif pin_tuple is None:
            neither += 1

    return SrdEffectCoverageReport(
        spell_count=spell_count,
        generic_tuple=generic_tuple,
        generic_combat_only=generic_combat,
        engine_modeled_in_registry=engine_modeled,
        manual_override_only=manual_only,
        neither_mapped=neither,
        with_unmapped_riders=riders,
    )