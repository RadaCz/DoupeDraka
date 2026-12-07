"""MVP wizard/cleric combat spells beyond the original MODELED_SPELL_EFFECTS slice."""

from __future__ import annotations

import random

from app.engine.conditions import monster_next_attack_advantage, monster_unconscious
from app.engine.models import MonsterState
from app.engine.service import GameEngine
from app.engine.spells import MODELED_SPELL_EFFECTS
from tests.test_spells import begin_combat, create_hero, force_high_rolls


def test_modeled_chapter_one_spell_registry():
    for name in ("Guiding Bolt", "Inflict Wounds", "Thunderwave", "Sleep"):
        assert name in MODELED_SPELL_EFFECTS


def test_guiding_bolt_hit_grants_next_attack_advantage():
    game = GameEngine(random.Random(1))
    force_high_rolls(game)
    hero = create_hero("cleric", wisdom=16)
    hero.prepared_spells = list(hero.prepared_spells) + ["Guiding Bolt"]
    monster = MonsterState(hp=40, max_hp=40, armor_class=10)
    result, _ = game.resolve_action(hero, "cast Guiding Bolt at goblin", monster)
    assert result.state_changed
    assert result.spell_facts["effect"]["damage"] > 0
    assert monster_next_attack_advantage(monster)
    assert hero.spell_slots == {1: 1}


def test_sleep_puts_low_hp_enemy_to_sleep():
    game = GameEngine(random.Random(1))
    force_high_rolls(game)
    hero = create_hero("wizard", intelligence=16)
    hero.known_spells = list(hero.known_spells) + ["Sleep"]
    monster = MonsterState(hp=7, max_hp=7, armor_class=10)
    begin_combat(hero)
    from app.engine.class_features import mark_player_turn_start

    mark_player_turn_start(hero)
    result, _ = game.resolve_action(hero, "cast Sleep at goblin", monster)
    assert result.state_changed
    assert result.spell_facts["effect"]["asleep"] is True
    assert monster_unconscious(monster)
    assert hero.spell_slots == {1: 1}
    beats = [beat for beat in (result.resolution or {}).get("beats") or [] if beat.get("kind") == "spell_effect"]
    assert beats and beats[0]["asleep"] is True
    assert beats[0]["sleep_pool"] >= monster.hp


def test_sleep_damage_wakes_target():
    game = GameEngine(random.Random(1))
    force_high_rolls(game)
    hero = create_hero("wizard")
    hero.known_spells = list(hero.known_spells) + ["Sleep", "Fire Bolt"]
    monster = MonsterState(hp=7, max_hp=7, armor_class=10)
    begin_combat(hero)
    from app.engine.class_features import mark_player_turn_start

    mark_player_turn_start(hero)
    game.resolve_action(hero, "cast Sleep at goblin", monster)
    assert monster_unconscious(monster)
    mark_player_turn_start(hero)
    bolt, _ = game.resolve_action(hero, "cast Fire Bolt at goblin", monster)
    assert bolt.state_changed
    assert not monster_unconscious(monster)


def test_thunderwave_deals_con_save_damage():
    game = GameEngine(random.Random(1))
    force_high_rolls(game)
    hero = create_hero("wizard")
    hero.known_spells = list(hero.known_spells) + ["Thunderwave"]
    monster = MonsterState(hp=30, max_hp=30, armor_class=10, saving_throws={"constitution": 0})
    hero.combat_distance_ft = 10
    hero.in_combat = True
    hero.combat_turn = "player"
    from app.engine.class_features import mark_player_turn_start

    mark_player_turn_start(hero)
    result, _ = game.resolve_action(hero, "cast Thunderwave", monster)
    assert result.state_changed
    assert result.spell_facts["effect"]["damage"] > 0
    assert monster.hp < 30


def test_inflict_wounds_melee_touch_spell_attack():
    game = GameEngine(random.Random(1))
    force_high_rolls(game)
    hero = create_hero("cleric", wisdom=16)
    hero.prepared_spells = list(hero.prepared_spells) + ["Inflict Wounds"]
    monster = MonsterState(hp=50, max_hp=50, armor_class=10)
    hero.combat_distance_ft = 5
    hero.in_combat = True
    hero.combat_turn = "player"
    from app.engine.class_features import mark_player_turn_start

    mark_player_turn_start(hero)
    result, _ = game.resolve_action(hero, "cast Inflict Wounds at goblin", monster)
    assert result.state_changed
    assert result.spell_facts["effect"]["damage"] > 0