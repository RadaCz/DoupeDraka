"""DM-4.3.1 — Uncanny Dodge as a real reaction (Shield-window pattern)."""

from __future__ import annotations

import random

from app.engine.equipment import refresh_armor_class
from app.engine.models import MonsterState, RollResult
from app.engine.reactive_spells import PENDING_UNCANNY_DODGE, has_pending_reaction
from app.engine.service import GameEngine
from tests.test_spells import create_hero


def _rogue_l5() -> tuple[GameEngine, object]:
    game = GameEngine(random.Random(11))
    hero = create_hero("rogue", dexterity=16)
    hero.level = 5
    hero.uncanny_dodge_available = True
    refresh_armor_class(hero)
    return game, hero


def _orc() -> MonsterState:
    return MonsterState(
        name="Orc",
        hp=20,
        max_hp=20,
        armor_class=12,
        attack_bonus=3,
        damage="1d8+2",
        template_key="goblin",
    )


def test_enemy_hit_opens_uncanny_window_for_rogue():
    game, hero = _rogue_l5()
    hero.in_combat = True
    hero.armor_class = 12
    monster = _orc()
    events = game._resolve_enemy_hit_on_player(
        hero,
        monster,
        "goblin",
        label="attack",
        melee=True,
        natural=17,
        attack_total=20,
        attack_advantage=False,
        attack_disadvantage=False,
    )
    assert has_pending_reaction(hero)
    assert hero.combat_reaction_pending.get("kind") == PENDING_UNCANNY_DODGE
    assert hero.combat_turn == "reaction"
    assert any("uncanny" in e.casefold() for e in events)


def test_uncanny_dodge_halves_damage():
    game, hero = _rogue_l5()
    hero.in_combat = True
    hero.combat_turn = "reaction"
    hero.hp = 20
    hero.max_hp = 20
    hero.combat_reaction_pending = {
        "kind": PENDING_UNCANNY_DODGE,
        "monster_name": "Orc",
        "monster_key": "goblin",
        "label": "attack",
        "melee": True,
        "natural": 18,
        "attack_total": 22,
        "critical": False,
        "damage_dice": "1d8",
        "damage_bonus": 2,
    }
    monster = _orc()

    def _fixed_roll(dice, modifier=0, critical=False):
        return RollResult(dice, (8,), modifier, 8 + modifier)

    game.roll = _fixed_roll
    result, _ = game.resolve_action(hero, "uncanny dodge", monster)
    assert result.state_changed
    # Raw 10 halved to 5
    assert hero.hp == 15
    assert not has_pending_reaction(hero)
    assert (result.class_facts or {}).get("uncanny_dodge", {}).get("halved")
    assert any("halved" in e.casefold() or "uncanny" in e.casefold() for e in result.events)
    # Enemy turn completes into player turn, which refreshes reaction for the new round.
    assert hero.combat_turn == "player"


def test_uncanny_outside_window_refuses():
    game, hero = _rogue_l5()
    hero.in_combat = True
    hero.combat_turn = "player"
    hp_before = hero.hp
    result, _ = game.resolve_action(hero, "uncanny dodge", None)
    assert not result.state_changed
    assert hero.hp == hp_before


def test_fighter_cannot_use_uncanny():
    game = GameEngine(random.Random(3))
    hero = create_hero("fighter")
    hero.level = 5
    hero.uncanny_dodge_available = True
    hero.in_combat = True
    hero.combat_turn = "reaction"
    hero.combat_reaction_pending = {"kind": PENDING_UNCANNY_DODGE}
    monster = _orc()
    result, _ = game.resolve_action(hero, "uncanny dodge", monster)
    assert not result.state_changed
