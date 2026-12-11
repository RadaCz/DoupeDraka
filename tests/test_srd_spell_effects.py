"""SRD pin drives combat dice for migrated attack spells."""

from __future__ import annotations

import random

from app.engine.models import MonsterState
from app.engine.service import GameEngine
from app.engine.srd_spell_effects import (
    compute_srd_effect_coverage,
    parse_auto_damage_dice,
    srd_combat_effect_tuple,
    srd_spell_effect_tuple,
)
from app.engine.spells import SPELL_UNMAPPED_RIDERS, resolve_modeled_spell_effect
from tests.test_spells import create_hero, force_high_rolls


def test_fire_bolt_effect_from_pin():
    row = srd_combat_effect_tuple("Fire Bolt", caster_level=3)
    assert row == ("spell_attack", "1d10", None, None)
    assert resolve_modeled_spell_effect("Fire Bolt", caster_level=3) == row


def test_magic_missile_effect_from_pin_at_slot_one():
    row = srd_combat_effect_tuple("Magic Missile", caster_level=3, slot_level=1)
    assert row[0] == "auto_damage"
    assert row[1].replace(" ", "") == "3d4+3"


def test_parse_auto_damage_dice_magic_missile():
    assert parse_auto_damage_dice("3d4+3") == (3, "1d4", 3)


def test_burning_hands_save_damage_from_pin():
    row = srd_combat_effect_tuple("Burning Hands", slot_level=1)
    assert row == ("save_damage", "3d6", "dexterity", "half")
    assert resolve_modeled_spell_effect("Burning Hands", slot_level=1) == row


def test_sacred_flame_save_damage_from_pin():
    row = srd_combat_effect_tuple("Sacred Flame", caster_level=5)
    assert row == ("save_damage", "1d8", "dexterity", "none")
    assert resolve_modeled_spell_effect("Sacred Flame", caster_level=5) == row


def test_sleep_kind_from_pin():
    row = srd_combat_effect_tuple("Sleep", slot_level=1)
    assert row == ("sleep", "5d8", None, None)
    assert resolve_modeled_spell_effect("Sleep", slot_level=1) == row


def test_cure_wounds_heal_from_pin():
    row = srd_spell_effect_tuple("Cure Wounds", slot_level=1)
    assert row == ("heal", "1d8", None, None)
    assert resolve_modeled_spell_effect("Cure Wounds", slot_level=1) == row


def test_scorching_ray_multi_attack_from_desc_heuristic():
    row = srd_combat_effect_tuple("Scorching Ray", slot_level=2)
    assert row == ("multi_attack", "2d6", None, None)
    assert resolve_modeled_spell_effect("Scorching Ray", slot_level=2) == row


def test_acid_arrow_spell_attack_from_slot_damage():
    row = srd_combat_effect_tuple("Acid Arrow", slot_level=2)
    assert row == ("spell_attack", "4d4", None, None)


def test_call_lightning_save_damage_from_desc_heuristic():
    row = srd_combat_effect_tuple("Call Lightning", slot_level=3)
    assert row == ("save_damage", "3d10", "dexterity", "half")
    assert resolve_modeled_spell_effect("Call Lightning", slot_level=3) == row


def test_bless_concentration_buff_from_pin():
    row = srd_spell_effect_tuple("Bless")
    assert row == ("concentration_buff", "bless", None, None)


def test_pin_coverage_counts():
    report = compute_srd_effect_coverage()
    assert report.spell_count == 319
    assert report.generic_tuple >= 60
    assert report.generic_combat_only >= 55
    assert report.legacy_only == 0
    assert report.neither_mapped + report.generic_tuple + report.legacy_only == report.spell_count


def test_unmapped_riders_subset_of_generic_or_legacy():
    # True Strike has riders only — no combat/utility tuple until explicitly modeled.
    modeled_riders = {n for n in SPELL_UNMAPPED_RIDERS if n != "True Strike"}
    for name in modeled_riders:
        resolved = resolve_modeled_spell_effect(name, caster_level=5, slot_level=3)
        assert resolved is not None, name


def test_fire_bolt_and_magic_missile_cast_against_pin_dice():
    game = GameEngine(random.Random(2))
    force_high_rolls(game)
    hero = create_hero("wizard")
    hero.known_spells = ["Fire Bolt", "Magic Missile"]
    hero.prepared_spells = ["Fire Bolt", "Magic Missile"]
    monster = MonsterState(hp=30, max_hp=30, armor_class=10, name="Kobold")

    bolt, _ = game.resolve_action(hero, "cast Fire Bolt", monster)
    assert any("Fire Bolt" in e for e in bolt.events)

    mm, _ = game.resolve_action(hero, "cast Magic Missile", monster)
    assert any("Magic Missile" in e for e in mm.events)
    effect = mm.spell_facts.get("effect") or {}
    assert effect.get("srd_dice") == "3d4+3"
    assert effect.get("flat_bonus") == 3