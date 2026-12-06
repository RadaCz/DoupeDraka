"""Short/long rest discoverability and explore-cooldown clarity."""

import random

from app.director.scene_package import build_scene_package
from app.engine.economy_balance import SHORT_REST_FLAG
from app.engine.service import GameEngine


def test_explore_cooldown_does_not_sound_like_healing():
    game = GameEngine(random.Random(1))
    hero = game.create_character(1, "A", "human", "fighter")
    hero.exploration_cooldown = 1
    result, _ = game.resolve_action(hero, "search the area", None)
    line = result.events[0].casefold()
    assert "searching again so soon" in line
    assert "catch your breath" not in line
    assert "recover" not in line
    assert "hp" not in line


def test_scene_package_offers_short_rest_when_hurt_outside_hub():
    game = GameEngine(random.Random(2))
    hero = game.create_character(1, "A", "human", "fighter")
    hero.location = "The Vault of Echoes"
    hero.quest_flags["vault_unlocked"] = True
    hero.hp = max(1, hero.max_hp // 2)
    package = build_scene_package(hero)
    ids = {row["interaction_id"] for row in package["ui_suggestions"]}
    assert "rest.short" in ids
    assert "rest.long" not in ids
    short = next(row for row in package["ui_suggestions"] if row["interaction_id"] == "rest.short")
    assert short.get("action") == "take a short rest" or short.get("suggested_action_text") == "take a short rest"


def test_scene_package_offers_both_rests_at_hub():
    game = GameEngine(random.Random(3))
    hero = game.create_character(1, "A", "human", "fighter")
    hero.location = "The Whispering Cellar"
    hero.hp = max(1, hero.max_hp // 2)
    package = build_scene_package(hero)
    ids = {row["interaction_id"] for row in package["ui_suggestions"]}
    assert "rest.short" in ids
    assert "rest.long" in ids


def test_scene_package_hides_rest_when_dead():
    game = GameEngine(random.Random(7))
    hero = game.create_character(1, "A", "human", "fighter")
    hero.location = "The Whispering Cellar"
    hero.hp = 0
    hero.death_state = "fallen"
    package = build_scene_package(hero)
    ids = {row["interaction_id"] for row in package["ui_suggestions"]}
    assert "rest.short" not in ids
    assert "rest.long" not in ids


def test_post_combat_hint_points_to_short_rest():
    from app.engine.encounters import build_monster

    game = GameEngine(random.Random(4))
    hero = game.create_character(1, "A", "human", "fighter")
    hero.location = "The Whispering Cellar"
    hero.hp = 4
    skeleton = build_monster("normal", "skeleton")
    skeleton.hp = 1
    events: list[str] = []
    game._on_monster_killed_in_combat(hero, skeleton, events)
    joined = " ".join(events).casefold()
    assert "short rest" in joined
    assert "catch your breath" not in joined
    assert hero.hp == 4


def test_take_a_short_rest_action_heals_once():
    game = GameEngine(random.Random(5))
    hero = game.create_character(1, "A", "human", "fighter")
    hero.location = "The Sunken Corridor"
    hero.hp = 5
    first, _ = game.resolve_action(hero, "take a short rest", None)
    assert first.state_changed
    assert hero.hp > 5
    assert hero.quest_flags.get(SHORT_REST_FLAG)
    second, _ = game.resolve_action(hero, "take a short rest", None)
    assert not second.state_changed
    assert "already took a short rest" in " ".join(second.events).casefold()
