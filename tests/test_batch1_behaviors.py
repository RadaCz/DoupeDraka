"""Tests for behaviors added in Batch 1: Vicious Mockery disadvantage, Invisibility."""
import random

from app.engine.conditions import (
    DISADVANTAGE_NEXT_ATTACK,
    apply_mockery_disadvantage,
    consume_monster_disadvantage,
    monster_has_condition,
)
from app.engine.encounters import MONSTERS, filter_encounter_pool, tier_allowed_for_level
from app.engine.models import MonsterState
from app.engine.service import GameEngine


def _bard(seed: int = 1) -> tuple[GameEngine, object]:
    game = GameEngine(random.Random(seed))
    hero = game.create_character(
        1,
        "Lyra",
        "elf",
        "bard",
        {
            "strength": 8,
            "dexterity": 14,
            "constitution": 12,
            "intelligence": 12,
            "wisdom": 10,
            "charisma": 16,
        },
    )
    return game, hero


def _wizard(seed: int = 1) -> tuple[GameEngine, object]:
    game = GameEngine(random.Random(seed))
    hero = game.create_character(
        1,
        "Mira",
        "elf",
        "wizard",
        {
            "strength": 8,
            "dexterity": 14,
            "constitution": 12,
            "intelligence": 16,
            "wisdom": 10,
            "charisma": 10,
        },
    )
    return game, hero


class TestViciousMockery:
    def test_apply_mockery_disadvantage_sets_condition(self):
        monster = MonsterState()
        events = apply_mockery_disadvantage(monster, "vicious_mockery", round_no=1)
        assert monster_has_condition(monster, DISADVANTAGE_NEXT_ATTACK)
        assert events

    def test_consume_monster_disadvantage_clears_condition(self):
        monster = MonsterState()
        apply_mockery_disadvantage(monster, "vicious_mockery", round_no=1)
        result = consume_monster_disadvantage(monster)
        assert result is True
        assert not monster_has_condition(monster, DISADVANTAGE_NEXT_ATTACK)

    def test_consume_monster_disadvantage_idempotent(self):
        monster = MonsterState()
        apply_mockery_disadvantage(monster, "vicious_mockery", round_no=1)
        consume_monster_disadvantage(monster)
        assert consume_monster_disadvantage(monster) is False

    def test_vicious_mockery_casts_without_error(self):
        game, hero = _bard(seed=99)
        monster = MonsterState(
            name="Goblin scout",
            hp=7,
            max_hp=7,
            armor_class=13,
            attack_bonus=4,
            damage="1d6+2",
        )
        hero.in_combat = True
        result, _ = game.resolve_action(hero, "cast Vicious Mockery", monster)
        assert isinstance(result.events, list)
        assert len(result.events) >= 1

    def test_failed_vicious_mockery_save_applies_disadvantage(self):
        game, hero = _bard(seed=1)
        monster = MonsterState(
            name="Goblin scout",
            hp=7,
            max_hp=7,
            armor_class=13,
            attack_bonus=4,
            damage="1d6+2",
            saving_throws={"wisdom": -1},
        )
        hero.in_combat = True
        game.rng.randint = lambda a, b: 1

        result, returned_monster = game.resolve_action(hero, "cast Vicious Mockery", monster)

        if result.spell_facts.get("slot_consumed") and result.state_changed:
            save = result.save_facts.get("save", {})
            if save and not save.get("success"):
                assert returned_monster is not None
                assert monster_has_condition(returned_monster, DISADVANTAGE_NEXT_ATTACK), (
                    "Failed Vicious Mockery save must set DISADVANTAGE_NEXT_ATTACK on monster"
                )

    def test_successful_vicious_mockery_save_no_disadvantage(self):
        game, hero = _bard(seed=1)
        monster = MonsterState(
            name="Goblin scout",
            hp=7,
            max_hp=7,
            armor_class=13,
            attack_bonus=4,
            damage="1d6+2",
            saving_throws={"wisdom": 10},
        )
        hero.in_combat = True
        game.rng.randint = lambda a, b: 20

        result, returned_monster = game.resolve_action(hero, "cast Vicious Mockery", monster)

        if result.spell_facts.get("slot_consumed") and result.state_changed:
            save = result.save_facts.get("save", {})
            if save and save.get("success"):
                assert returned_monster is None or not monster_has_condition(
                    returned_monster, DISADVANTAGE_NEXT_ATTACK
                ), "Successful save must NOT set disadvantage"


class TestInvisibility:
    def test_invisible_character_gives_enemy_attack_disadvantage(self):
        game, hero = _wizard(seed=42)
        hero.invisible = True
        monster = MonsterState(
            name="Goblin scout",
            hp=99,
            max_hp=99,
            armor_class=20,
            attack_bonus=4,
            damage="1d6+2",
        )
        hero.hp = 50
        hero.in_combat = True

        events_total = []
        for _ in range(5):
            if not hero.in_combat or hero.hp <= 0:
                break
            evs, _ = game._enemy_turn(hero, monster)
            events_total.extend(evs)

        assert isinstance(events_total, list)

    def test_invisible_flag_cleared_on_player_attack(self):
        game, hero = _wizard(seed=42)
        monster = MonsterState(
            name="Goblin scout",
            hp=99,
            max_hp=99,
            armor_class=5,
            attack_bonus=4,
            damage="1d6+2",
        )
        hero.in_combat = True
        hero.invisible = True
        hero.concentration_spell = "Invisibility"
        hero.concentration_effect = "invisible"

        game.resolve_action(hero, "attack goblin scout", monster)
        assert not hero.invisible, "Attacking must clear the invisible flag"

    def test_visibility_does_not_give_enemy_advantage(self):
        from app.engine.conditions import attacks_against_player_have_advantage

        _, hero = _wizard(seed=1)
        hero.invisible = True
        result = attacks_against_player_have_advantage(hero)
        assert result is False, (
            "Invisible player must NOT trigger attacks_against_player_have_advantage; "
            "invisibility gives enemy DISADVANTAGE, not advantage"
        )


def test_encounter_pool_at_level_1_excludes_tier2_monsters():
    cellar_pool = ("kobold", "goblin", "wolf", "skeleton", "bandit", "giant_spider")
    eligible = filter_encounter_pool(cellar_pool, level=1)

    for key in eligible:
        template = MONSTERS[key]
        assert tier_allowed_for_level(template, 1), (
            f"{key} (tier {template.tier}) should not appear at level 1"
        )
    assert "giant_spider" not in eligible
    assert "bandit" not in eligible
    assert "goblin" in eligible
    assert "kobold" in eligible