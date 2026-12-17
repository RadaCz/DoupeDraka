"""Rogue thieves' tools + Fighter Dex — natural Echo Ward bind (no E2E seeds)."""

from __future__ import annotations

import random

from app.engine.cellar_passage import carries_thieves_tools
from app.engine.echo_ward import FLAG_COMPLETE, ITEM_WARNING_CHARM
from app.engine.quests import main_quest_step_id
from app.engine.service import GameEngine
from tests.campaign_natural_helpers import (
    finish_river_scavengers_natural,
    pin_echo_skill_success,
    play_chip,
    resolve_echo_bind,
    resolve_echo_study_disarm_rogue_tools,
    run_green_hand_coda_and_echo_offer,
    run_green_hand_quiet_spine_from_shrine,
    travel_to_echo_crypt,
)


def _echo_spine_hero(game: GameEngine, name: str, character_class: str):
    hero = game.create_character(1, name, "human", character_class)
    hero.level = 3
    hero.gold = 80
    hero.location = "The Shrine of the Forgotten"
    hero.quest_flags = {
        "chapter_one_complete": True,
        "caldus_warden_victory_reported": True,
        "vault_unlocked": True,
        "bell_quest_complete": True,
        "mc_helped_bandit": True,
    }
    run_green_hand_quiet_spine_from_shrine(game, hero)
    finish_river_scavengers_natural(game, hero)
    run_green_hand_coda_and_echo_offer(game, hero)
    return hero


def test_natural_rogue_echo_ward_bind_with_thieves_tools():
    game = GameEngine(random.Random(52))
    hero = _echo_spine_hero(game, "Rogue Echo Bind", "rogue")
    assert carries_thieves_tools(hero)
    pin_echo_skill_success(game)
    travel_to_echo_crypt(game, hero)
    resolve_echo_study_disarm_rogue_tools(game, hero)
    play_chip(game, hero, "crypt.bind_echo_ward")

    assert hero.quest_flags.get(FLAG_COMPLETE)
    assert ITEM_WARNING_CHARM in hero.inventory
    assert main_quest_step_id(hero.quest_flags) is None


def test_natural_fighter_echo_ward_bind_with_dex_disarm():
    game = GameEngine(random.Random(53))
    hero = _echo_spine_hero(game, "Fighter Echo Bind", "fighter")
    pin_echo_skill_success(game)
    travel_to_echo_crypt(game, hero)
    resolve_echo_bind(game, hero)

    assert hero.quest_flags.get(FLAG_COMPLETE)
    assert ITEM_WARNING_CHARM in hero.inventory
    assert main_quest_step_id(hero.quest_flags) is None