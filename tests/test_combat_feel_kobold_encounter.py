"""P0 encounter pacing — kobold @ 60 ft vs common L1 builds (no global distance changes)."""

from __future__ import annotations

import random

import pytest

from app.engine.combat_positioning import apply_player_movement, init_combat_distance
from app.engine.combat_range import evaluate_player_attack_range
from app.engine.class_features import use_dash_action
from app.engine.equipment import WEAPONS, equipped_weapon
from app.engine.models import MonsterState
from app.engine.service import GameEngine
from tests.test_spells import create_hero, force_high_rolls


@pytest.fixture
def game() -> GameEngine:
    return GameEngine(random.Random(11))


def _melee_hero(game: GameEngine, cls: str, package: str | None = None):
    from app.engine.character_creation import DEFAULT_EQUIPMENT_PACKAGE

    if package is None:
        package = DEFAULT_EQUIPMENT_PACKAGE[cls]
    hero = game.create_character(
        1,
        f"Hero-{cls}",
        "human",
        cls,
        {
            "strength": 14,
            "dexterity": 14,
            "constitution": 14,
            "intelligence": 10,
            "wisdom": 12,
            "charisma": 10,
        },
        equipment_package=package,
    )
    hero.in_combat = True
    hero.combat_turn = "player"
    hero.combatant = {"name": "Kobold skirmisher", "template_key": "kobold"}
    init_combat_distance(hero, "kobold")
    assert hero.combat_distance_ft == 60
    return hero


def test_kobold_opens_at_60_ft(game: GameEngine):
    hero = _melee_hero(game, "fighter")
    assert hero.combat_distance_ft == 60


@pytest.mark.parametrize("cls", ["fighter", "rogue", "cleric"])
def test_melee_class_cannot_strike_at_60_ft(game: GameEngine, cls: str):
    hero = _melee_hero(game, cls)
    weapon = equipped_weapon(hero) or WEAPONS["longsword"]
    assert not evaluate_player_attack_range(hero, weapon).allowed


def test_wizard_fire_bolt_allowed_at_60_ft(game: GameEngine):
    force_high_rolls(game)
    hero = create_hero("wizard", intelligence=16)
    hero.in_combat = True
    hero.combat_turn = "player"
    init_combat_distance(hero, "kobold")
    assert hero.combat_distance_ft == 60
    monster = MonsterState(
        name="Kobold skirmisher",
        hp=5,
        max_hp=5,
        armor_class=12,
        attack_bonus=3,
        damage="1d4+1",
        template_key="kobold",
    )
    if "Fire Bolt" not in hero.known_spells:
        hero.known_spells.append("Fire Bolt")
    result, _ = game.resolve_action(hero, "cast Fire Bolt", monster)
    assert result.state_changed


def test_sprint_plus_movement_closes_melee_gap(game: GameEngine):
    """30 ft move + Sprint (Action, +30 ft) closes from 60 ft to within 5 ft melee."""
    fighter = _melee_hero(game, "fighter")
    apply_player_movement(fighter, -30)
    assert fighter.combat_distance_ft == 30
    ok, _, _ = use_dash_action(fighter)
    assert ok
    apply_player_movement(fighter, -30)
    assert fighter.combat_distance_ft <= 5