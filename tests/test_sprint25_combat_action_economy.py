"""Sprint 25 — unified combat action / bonus / reaction economy."""

import random
from dataclasses import asdict

import pytest

from app.db import decode_character_state, encode_character_state
from app.engine.class_features import mark_player_turn_start
from app.engine.models import CharacterState
from app.engine.combat_action_economy import (
    economy_snapshot,
    has_legitimate_bonus_action,
    reset_player_turn_economy,
    should_advance_enemy_after_player_activity,
    spend_action,
    spend_bonus_action,
)
from app.engine.models import MonsterState
from app.engine.service import GameEngine

from tests.test_spells import create_hero, force_high_rolls


def _player_combat(hero, monster: MonsterState | None = None):
    hero.in_combat = True
    hero.combat_turn = "player"
    hero.combat_round = 1
    mark_player_turn_start(hero)
    return monster or MonsterState(name="Goblin", hp=30, max_hp=30, armor_class=12)


def _durable_monster() -> MonsterState:
    return MonsterState(name="Goblin", hp=80, max_hp=80, armor_class=18)


def test_turn_start_resets_action_pools():
    hero = create_hero("fighter")
    hero.in_combat = True
    hero.combat_turn = "player"
    hero.combat_flags = {
        **hero.combat_flags,
        "action_used": True,
        "bonus_action_used": True,
        "reaction_used": True,
    }
    mark_player_turn_start(hero)
    snap = economy_snapshot(hero)
    assert snap["action_available"] is True
    assert snap["bonus_available"] is True
    assert snap["reaction_available"] is True


def test_dodge_does_not_carry_out_of_combat():
    game = GameEngine(random.Random(0))
    hero = create_hero("fighter")
    hero.in_combat = True
    hero.dodging = True

    game._exit_combat(hero)

    assert hero.in_combat is False
    assert hero.dodging is False


def test_cannot_spend_action_or_bonus_twice():
    hero = create_hero("rogue")
    _player_combat(hero)
    assert spend_action(hero)[0]
    assert not spend_action(hero)[0]
    hero.combat_flags["action_used"] = False
    assert spend_bonus_action(hero)[0]
    assert not spend_bonus_action(hero)[0]


def test_healing_word_uses_bonus_without_ending_turn():
    game = GameEngine(random.Random(7))
    force_high_rolls(game)
    bard = create_hero("bard", charisma=16)
    bard.prepared_spells = ["Healing Word"]
    bard.known_spells = ["Healing Word"]
    bard.spell_slots = {1: 1}
    bard.hp = 8
    bard.max_hp = 20
    monster = _player_combat(bard)
    result, m = game.resolve_action(bard, "cast Healing Word", monster)
    assert result.state_changed
    assert result.spell_facts["effect"]["action_cost"] == "bonus"
    assert bard.combat_flags.get("bonus_action_used")
    assert not bard.combat_flags.get("action_used")
    assert bard.combat_turn == "player"
    assert m is monster and m.hp == 30


def test_healing_word_rejected_when_bonus_spent():
    game = GameEngine(random.Random(7))
    bard = create_hero("bard", charisma=16)
    bard.prepared_spells = ["Healing Word"]
    bard.known_spells = ["Healing Word"]
    bard.spell_slots = {1: 1}
    bard.hp = 8
    monster = _player_combat(bard)
    spend_bonus_action(bard)
    result, _ = game.resolve_action(bard, "cast Healing Word", monster)
    assert not result.state_changed
    assert bard.spell_slots == {1: 1}


def test_second_wind_bonus_then_attack_same_turn():
    game = GameEngine(random.Random(9))
    game.rng.randint = lambda low, high: high
    fighter = create_hero("fighter", constitution=14)
    fighter.hp = 8
    fighter.second_wind_available = True
    monster = _player_combat(fighter)
    result_sw, _ = game.resolve_action(fighter, "second wind", monster)
    assert result_sw.state_changed
    assert fighter.combat_turn == "player"
    assert fighter.combat_flags.get("bonus_action_used")
    assert not fighter.combat_flags.get("action_used")
    result_atk, _ = game.resolve_action(fighter, "attack Goblin", monster)
    assert result_atk.state_changed
    assert any("Attack" in line for line in result_atk.events)


def test_arcane_recovery_blocked_in_combat():
    wizard = create_hero("wizard", intelligence=16)
    wizard.arcane_recovery_available = True
    wizard.arcane_recovery_ready = True
    wizard.spell_slots = {1: 0}
    _player_combat(wizard)
    from app.engine.class_features import use_arcane_recovery

    ok, lines, _ = use_arcane_recovery(wizard)
    assert not ok
    assert any("combat" in line.casefold() for line in lines)


def test_combat_economy_flags_survive_encode_roundtrip():
    hero = create_hero("cleric")
    _player_combat(hero)
    spend_bonus_action(hero)
    hero.combat_flags["action_used"] = True
    payload = encode_character_state(asdict(hero))
    restored = CharacterState(**decode_character_state(payload))
    assert restored.combat_flags.get("bonus_action_used")
    assert restored.combat_flags.get("action_used")


def test_attack_then_second_wind_same_player_round():
    game = GameEngine(random.Random(11))
    game.rng.randint = lambda _low, high: min(14, high)
    fighter = create_hero("fighter", constitution=14)
    fighter.hp = 18
    fighter.second_wind_available = True
    monster = _player_combat(fighter)
    result_atk, _ = game.resolve_action(fighter, "attack Goblin", monster)
    assert result_atk.state_changed
    assert fighter.combat_round == 1
    assert fighter.combat_turn == "player"
    assert fighter.combat_flags.get("action_used")
    assert not fighter.combat_flags.get("bonus_action_used")
    assert has_legitimate_bonus_action(fighter)
    assert not should_advance_enemy_after_player_activity(fighter)
    result_sw, _ = game.resolve_action(fighter, "second wind", monster)
    assert result_sw.state_changed
    # Spending both action pools does not discard movement from the same turn.
    assert fighter.combat_turn == "player"
    assert fighter.combat_round == 1
    assert fighter.combat_movement_remaining_ft == fighter.speed
    assert not should_advance_enemy_after_player_activity(fighter)
    end, _ = game.resolve_action(fighter, "end turn", monster)
    assert end.state_changed
    assert fighter.combat_round >= 2


def test_rogue_l1_attack_then_hide_same_round():
    """L1 Hide is a bonus action. Spending the action must not skip it."""
    game = GameEngine(random.Random(3))
    rogue = create_hero("rogue", dexterity=16)
    assert rogue.level == 1
    rogue.hp = 40
    rogue.max_hp = 40
    monster = _player_combat(rogue, _durable_monster())
    game.rng.randint = lambda _low, high: min(12, high)
    assert has_legitimate_bonus_action(rogue)
    attack, _ = game.resolve_action(rogue, "attack Goblin", monster)
    assert attack.state_changed
    assert rogue.combat_turn == "player"
    assert rogue.combat_round == 1
    assert rogue.combat_flags.get("action_used")
    assert not rogue.combat_flags.get("bonus_action_used")
    assert not should_advance_enemy_after_player_activity(rogue)
    hide, _ = game.resolve_action(rogue, "hide", monster)
    assert hide.state_changed
    assert any(line.startswith("Hide") for line in hide.events)
    assert rogue.combat_round == 1
    assert rogue.combat_turn == "player"
    assert rogue.combat_movement_remaining_ft == rogue.speed
    end, _ = game.resolve_action(rogue, "end turn", monster)
    assert end.state_changed
    assert rogue.combat_round >= 2


def test_rogue_hide_then_attack_same_round():
    game = GameEngine(random.Random(3))
    rogue = create_hero("rogue", dexterity=16)
    rogue.level = 2
    rogue.hp = 40
    rogue.max_hp = 40
    monster = _player_combat(rogue, _durable_monster())
    game.rng.randint = lambda _low, high: min(12, high)
    hide_result, _ = game.resolve_action(rogue, "hide", monster)
    assert hide_result.state_changed
    assert rogue.combat_flags.get("bonus_action_used")
    assert not should_advance_enemy_after_player_activity(rogue)
    assert rogue.combat_round == 1
    attack_result, _ = game.resolve_action(rogue, "attack Goblin", monster)
    assert attack_result.state_changed
    assert rogue.in_combat
    assert rogue.combat_round == 1
    assert rogue.combat_flags.get("action_used")
    assert rogue.combat_flags.get("bonus_action_used")
    assert rogue.combat_movement_remaining_ft == rogue.speed


def test_cleric_healing_word_then_sacred_flame():
    game = GameEngine(random.Random(4))
    force_high_rolls(game)
    cleric = create_hero("cleric", wisdom=16)
    cleric.prepared_spells = ["Healing Word", "Sacred Flame"]
    cleric.known_spells = ["Healing Word", "Sacred Flame"]
    cleric.spell_slots = {1: 1}
    cleric.hp = 6
    cleric.max_hp = 30
    monster = _player_combat(cleric, _durable_monster())
    hw, _ = game.resolve_action(cleric, "cast Healing Word", monster)
    assert hw.state_changed
    assert cleric.combat_flags.get("bonus_action_used")
    assert not cleric.combat_flags.get("action_used")
    assert cleric.combat_turn == "player"
    assert cleric.combat_round == 1
    sf, _ = game.resolve_action(cleric, "cast Sacred Flame", monster)
    assert sf.state_changed
    assert cleric.in_combat
    assert cleric.combat_round == 1
    assert cleric.combat_flags.get("action_used")
    assert cleric.combat_flags.get("bonus_action_used")
    assert cleric.combat_movement_remaining_ft == cleric.speed


def test_action_keeps_turn_open_for_split_movement_without_bonus_action():
    game = GameEngine(random.Random(2))
    wizard = create_hero("wizard", intelligence=16)
    wizard.hp = 30
    wizard.max_hp = 30
    monster = _player_combat(wizard, _durable_monster())
    game.rng.randint = lambda _low, high: min(10, high)
    assert not has_legitimate_bonus_action(wizard)
    wizard.prepared_spells = ["Fire Bolt"]
    wizard.known_spells = ["Fire Bolt"]
    result, _ = game.resolve_action(wizard, "cast Fire Bolt", monster)
    assert result.state_changed
    assert wizard.in_combat
    assert wizard.combat_turn == "player"
    assert wizard.combat_round == 1
    assert wizard.combat_flags.get("action_used")
    assert wizard.combat_movement_remaining_ft == wizard.speed
    assert not any("attack misses" in line.casefold() or "hits you" in line.casefold() for line in result.events)

    first_move, _ = game.resolve_action(wizard, "advance 15 ft", monster)
    assert first_move.state_changed
    assert wizard.combat_turn == "player"
    assert wizard.combat_round == 1
    assert wizard.combat_flags.get("action_used")
    assert wizard.combat_movement_remaining_ft == wizard.speed - 15

    last_move, _ = game.resolve_action(wizard, "advance 15 ft", monster)
    assert last_move.state_changed
    assert wizard.combat_turn == "player"
    assert wizard.combat_round == 2
    assert wizard.combat_movement_remaining_ft == wizard.speed
    assert not wizard.combat_flags.get("action_used")
    assert any("attack misses" in line.casefold() or "hits you" in line.casefold() for line in last_move.events)


def test_dodge_survives_split_movement_and_expires_at_next_turn_start(monkeypatch):
    game = GameEngine(random.Random(2))
    wizard = create_hero("wizard", intelligence=16)
    wizard.hp = 100
    wizard.max_hp = 100
    monster = _player_combat(wizard, _durable_monster())
    wizard.combat_distance_ft = 20
    from app.engine.service_combat_turn import CombatEnemyTurn

    strike_disadvantage = []
    original_strike = CombatEnemyTurn.enemy_melee_strike
    original_ranged_strike = CombatEnemyTurn.enemy_ranged_strike

    def capture_strike(surface, character, foe, key, *, attack_advantage, attack_disadvantage):
        strike_disadvantage.append(attack_disadvantage)
        return original_strike(
            surface,
            character,
            foe,
            key,
            attack_advantage=attack_advantage,
            attack_disadvantage=attack_disadvantage,
        )

    def capture_ranged_strike(surface, character, foe, profile, *, attack_advantage, attack_disadvantage):
        strike_disadvantage.append(attack_disadvantage)
        return original_ranged_strike(
            surface,
            character,
            foe,
            profile,
            attack_advantage=attack_advantage,
            attack_disadvantage=attack_disadvantage,
        )

    monkeypatch.setattr(CombatEnemyTurn, "enemy_melee_strike", capture_strike)
    monkeypatch.setattr(CombatEnemyTurn, "enemy_ranged_strike", capture_ranged_strike)
    defend, _ = game.resolve_action(wizard, "defend", monster)
    assert defend.state_changed
    assert wizard.dodging
    assert wizard.combat_round == 1
    assert strike_disadvantage == []

    first_move, _ = game.resolve_action(wizard, "step back 15 ft", monster)
    assert first_move.state_changed
    assert wizard.dodging
    assert wizard.combat_round == 1
    assert strike_disadvantage == []

    last_move, _ = game.resolve_action(wizard, "step back 15 ft", monster)
    assert last_move.state_changed
    assert strike_disadvantage == [True]
    assert wizard.dodging is False  # The enemy turn completed; the next player turn began.
    assert wizard.combat_round == 2


def test_dodge_disadvantage_applies_to_first_opportunity_attack(monkeypatch):
    from app.engine.service_combat_turn import CombatEnemyTurn

    game = GameEngine(random.Random(2))
    wizard = create_hero("wizard", intelligence=16)
    wizard.hp = 100
    wizard.max_hp = 100
    monster = _player_combat(wizard, _durable_monster())
    wizard.combat_distance_ft = 5
    strike_disadvantage = []
    original_strike = CombatEnemyTurn.enemy_melee_strike
    original_ranged_strike = CombatEnemyTurn.enemy_ranged_strike

    def capture_strike(surface, character, foe, key, *, attack_advantage, attack_disadvantage):
        strike_disadvantage.append(attack_disadvantage)
        return original_strike(
            surface,
            character,
            foe,
            key,
            attack_advantage=attack_advantage,
            attack_disadvantage=attack_disadvantage,
        )

    def capture_ranged_strike(surface, character, foe, profile, *, attack_advantage, attack_disadvantage):
        strike_disadvantage.append(attack_disadvantage)
        return original_ranged_strike(
            surface,
            character,
            foe,
            profile,
            attack_advantage=attack_advantage,
            attack_disadvantage=attack_disadvantage,
        )

    monkeypatch.setattr(CombatEnemyTurn, "enemy_melee_strike", capture_strike)
    monkeypatch.setattr(CombatEnemyTurn, "enemy_ranged_strike", capture_ranged_strike)
    defend, _ = game.resolve_action(wizard, "defend", monster)
    assert defend.state_changed
    assert wizard.dodging
    assert wizard.combat_round == 1

    first_move, _ = game.resolve_action(wizard, "step back 15 ft", monster)
    assert first_move.state_changed
    assert any("opportunity attack" in line.casefold() for line in first_move.events)
    assert strike_disadvantage == [True]
    assert wizard.dodging is True
    assert wizard.combat_round == 1

    last_move, _ = game.resolve_action(wizard, "step back 15 ft", monster)
    assert last_move.state_changed
    assert strike_disadvantage == [True, True]
    assert wizard.dodging is False
    assert wizard.combat_round == 2


def test_action_surge_remains_available_after_moving_before_first_action(monkeypatch):
    game = GameEngine(random.Random(2))
    fighter = create_hero("fighter", strength=16)
    fighter.level = 2
    fighter.action_surge_available = True
    fighter.second_wind_available = False
    fighter.hp = 100
    fighter.max_hp = 100
    monster = _player_combat(fighter, _durable_monster())
    fighter.combat_distance_ft = 30
    enemy_turns = []
    original_enemy_turn = game._enemy_turn

    def count_enemy_turn(character, foe, disadvantage=False):
        enemy_turns.append(character.combat_round)
        return original_enemy_turn(character, foe, disadvantage=disadvantage)

    monkeypatch.setattr(game, "_enemy_turn", count_enemy_turn)
    moved, _ = game.resolve_action(fighter, "advance 30 ft", monster)
    assert moved.state_changed
    assert fighter.combat_movement_remaining_ft == 0

    first_action, _ = game.resolve_action(fighter, "attack Goblin", monster)
    assert first_action.state_changed
    assert fighter.combat_turn == "player"
    assert fighter.action_surge_available
    assert enemy_turns == []

    surge, _ = game.resolve_action(fighter, "Action Surge", monster)
    assert surge.state_changed
    assert not fighter.action_surge_available
    assert fighter.combat_turn == "player"

    second_action, _ = game.resolve_action(fighter, "attack Goblin", monster)
    assert second_action.state_changed
    assert enemy_turns == [1]
    assert fighter.combat_turn == "player"
    assert fighter.combat_round == 2


@pytest.mark.parametrize("enemy_condition", ["unconscious", "turned"])
def test_nonacting_enemy_still_advances_initiative_and_ticks_conditions_once(enemy_condition):
    from app.engine.conditions import apply_monster_condition, apply_player_condition

    game = GameEngine(random.Random(3))
    wizard = create_hero("wizard", intelligence=16)
    monster = _player_combat(wizard, _durable_monster())
    apply_monster_condition(monster, enemy_condition, "test", applied_at_round=1)
    apply_player_condition(wizard, "dazed", "test", applied_at_round=1, duration_rounds=2)

    result, _ = game.resolve_action(wizard, "end turn", monster)

    assert result.state_changed
    assert wizard.combat_turn == "player"
    assert wizard.combat_round == 2
    dazed = next(c for c in wizard.conditions if c["condition_id"] == "dazed")
    assert dazed["duration_rounds"] == 1


def test_end_turn_closes_partial_action_pool():
    game = GameEngine(random.Random(5))
    game.rng.randint = lambda _low, high: min(14, high)
    fighter = create_hero("fighter", constitution=14)
    fighter.hp = 10
    fighter.second_wind_available = True
    monster = _player_combat(fighter)
    game.resolve_action(fighter, "attack Goblin", monster)
    assert fighter.combat_turn == "player"
    end, _ = game.resolve_action(fighter, "end turn", monster)
    assert end.state_changed
    assert any("end your turn" in line.casefold() for line in end.events)
    assert any("misses" in line.casefold() or "hits" in line.casefold() for line in end.events)
    assert fighter.combat_round >= 2


def test_denied_second_wind_does_not_consume_bonus():
    game = GameEngine(random.Random(1))
    bard = create_hero("bard")
    monster = _player_combat(bard)
    result, _ = game.resolve_action(bard, "second wind", monster)
    assert not result.state_changed
    assert not bard.combat_flags.get("bonus_action_used")


def test_denied_spell_does_not_consume_slot():
    game = GameEngine(random.Random(3))
    cleric = create_hero("cleric", wisdom=16)
    cleric.prepared_spells = ["Sacred Flame"]
    cleric.known_spells = ["Sacred Flame"]
    cleric.spell_slots = {1: 1}
    monster = _player_combat(cleric)
    spend_action(cleric)
    result, _ = game.resolve_action(cleric, "cast Sacred Flame", monster)
    assert not result.state_changed
    assert cleric.spell_slots == {1: 1}


def test_exit_combat_clears_encounter_economy_flags():
    """Victory/_exit_combat must not leave action_used for the next fight."""
    game = GameEngine(random.Random(11))
    hero = create_hero("fighter")
    hero.in_combat = True
    hero.combat_turn = "player"
    hero.combat_flags = {
        **hero.combat_flags,
        "action_used": True,
        "bonus_action_used": True,
        "reaction_used": True,
    }
    game._exit_combat(hero)
    assert hero.in_combat is False
    assert "action_used" not in hero.combat_flags
    assert "bonus_action_used" not in hero.combat_flags
    assert "reaction_used" not in hero.combat_flags


def test_scripted_explore_encounter_starts_fresh_player_economy(monkeypatch):
    """Explore-triggered fights must mark player turn start (clear stale spend)."""
    game = GameEngine(random.Random(1))
    force_high_rolls(game)
    hero = create_hero("fighter")
    hero.location = "The Whispering Cellar"
    hero.combat_flags = {
        **hero.combat_flags,
        "action_used": True,
        "bonus_action_used": True,
    }

    class _Fixed:
        total = 1
        values = [1]
        modifier = 0

    monkeypatch.setattr(game, "roll", lambda *args, **kwargs: _Fixed())
    result, monster = game.resolve_action(hero, "explore", None)
    assert result.state_changed
    assert monster is not None
    assert hero.in_combat is True
    assert hero.combat_turn == "player"
    assert hero.combat_flags.get("action_used") is False
    assert hero.combat_flags.get("bonus_action_used") is False
    ok, reason = spend_action(hero)
    assert ok, reason
