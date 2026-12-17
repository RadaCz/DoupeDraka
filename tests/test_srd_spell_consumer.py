"""Migrated spells share one beat, recorded before the enemy turn.

Facts come from the pinned 5e-bits 2014 dump. Condition ids the engine applies
must be in that dump or the engine allowlist. The PDF conditions file stays
a CI lock and is not read here.
"""

from __future__ import annotations

import random

import pytest

from app.engine.class_features import mark_player_turn_start
from app.engine.models import MonsterState
from app.engine.service import GameEngine
from app.engine.srd_catalog import (
    UnknownConditionError,
    require_condition_id,
    srd_condition_definition,
    srd_damage_type_ids,
    srd_spell_facts,
)
from tests.test_spells import begin_combat, create_hero, force_high_rolls


def _effect(result):
    beats = [
        beat
        for beat in (result.resolution or {}).get("beats") or []
        if beat.get("kind") == "spell_effect"
    ]
    assert len(beats) == 1
    return beats[0]


def test_catalog_loads_migrated_spells_and_conditions():
    aid = srd_spell_facts("Aid")
    assert aid is not None
    assert aid["level"] == 2
    assert aid["school"] == "abjuration"
    assert aid["range"] == "30 feet"
    detect = srd_spell_facts("Detect Magic")
    assert detect is not None
    assert detect["school"] == "divination"
    assert detect["duration"].startswith("Concentration")
    assert "can't see" in (srd_condition_definition("blinded") or "")
    assert "fire" in srd_damage_type_ids()
    require_condition_id("paralyzed")
    require_condition_id("dazed")
    with pytest.raises(UnknownConditionError):
        require_condition_id("sanctuary")


def test_detect_magic_stays_honest_and_cites_the_extract():
    game = GameEngine(random.Random(1))
    hero = create_hero("wizard")
    before = dict(hero.spell_slots)
    from tests.test_spells import grant_wizard_spell

    grant_wizard_spell(hero, "Detect Magic")
    result, _ = game.resolve_action(hero, "cast Detect Magic", None)
    assert not result.state_changed
    assert hero.spell_slots == before
    assert "spell resolved, effect not yet modeled" in result.events[0].lower()
    assert result.spell_facts["srd"]["school"] == "divination"
    beat = _effect(result)
    assert beat["utility_effect"] == "not_modeled"
    assert beat["srd"]["level"] == 1


def _no_bonus_spell(hero) -> None:
    """A leftover Healing Word would keep the turn open, so the foe never acts."""
    blocked = {"healing word", "shield of faith", "misty step"}
    hero.prepared_spells = [name for name in hero.prepared_spells if name.casefold() not in blocked]
    hero.known_spells = [name for name in hero.known_spells if name.casefold() not in blocked]


def test_cure_wounds_beat_snapshots_hp_before_the_enemy_turn():
    game = GameEngine(random.Random(1))
    force_high_rolls(game)
    hero = create_hero("cleric", wisdom=16)
    hero.hp = 10
    hero.max_hp = 30
    _no_bonus_spell(hero)
    if "Cure Wounds" not in hero.prepared_spells:
        hero.prepared_spells.append("Cure Wounds")
    begin_combat(hero)
    mark_player_turn_start(hero)
    hero.combat_movement_remaining_ft = 0
    monster = MonsterState(name="Goblin scout", hp=40, max_hp=40, armor_class=10)
    result, _ = game.resolve_action(hero, "cast Cure Wounds", monster)
    beat = _effect(result)
    assert beat["spell_name"] == "Cure Wounds"
    assert beat["srd"]["level"] == 1
    healed = beat["hero"]["hp_current"]
    assert healed == 10 + beat["healing"]
    assert healed > hero.hp


def test_aid_beat_snapshots_the_bolster_before_the_enemy_turn():
    game = GameEngine(random.Random(1))
    force_high_rolls(game)
    hero = create_hero("cleric")
    hero.hp = 8
    hero.max_hp = 10
    hero.spell_slots[2] = 1
    hero.max_spell_slots[2] = 1
    _no_bonus_spell(hero)
    if "Aid" not in hero.prepared_spells:
        hero.prepared_spells.append("Aid")
    begin_combat(hero)
    mark_player_turn_start(hero)
    hero.combat_movement_remaining_ft = 0
    monster = MonsterState(name="Goblin scout", hp=40, max_hp=40, armor_class=10)
    result, _ = game.resolve_action(hero, "cast Aid", monster)
    beat = _effect(result)
    assert beat["max_hp_bonus"] == 5
    assert beat["srd"]["level"] == 2
    assert beat["hero"]["hp_current"] == 13
    assert beat["hero"]["hp_current"] > hero.hp


def test_paralyzed_caster_does_not_hold_the_turn_for_a_bonus_spell():
    """Healing Word would normally keep the turn open. Paralysis does not."""
    from app.engine.conditions import apply_player_condition

    game = GameEngine(random.Random(1))
    force_high_rolls(game)
    hero = create_hero("cleric", wisdom=16)
    assert any(name.casefold() == "healing word" for name in hero.prepared_spells)
    hero.hp = 20
    hero.max_hp = 20
    before_slots = dict(hero.spell_slots)
    begin_combat(hero)
    mark_player_turn_start(hero)
    apply_player_condition(hero, "paralyzed", "ghoul", applied_at_round=hero.combat_round)
    monster = MonsterState(name="Goblin scout", hp=40, max_hp=40, armor_class=10)
    result, _ = game.resolve_action(hero, "cast Cure Wounds", monster)
    assert hero.spell_slots == before_slots
    assert hero.hp < 20
    enemy = [
        beat
        for beat in (result.resolution or {}).get("beats") or []
        if beat.get("actor") == "enemy"
    ]
    assert enemy
