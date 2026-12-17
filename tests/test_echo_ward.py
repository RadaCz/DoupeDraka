"""Echo Ward — post–Green Hand magic/crypt conflict."""

from __future__ import annotations

import random

from app.engine.echo_ward import FLAG_ACCEPTED, FLAG_COMPLETE, FLAG_STUDIED
from app.engine.service import GameEngine


def test_echo_ward_study_disarm_bind():
    game = GameEngine(random.Random(11))
    hero = game.create_character(1, "Echo", "human", "cleric")
    hero.level = 3
    hero.location = "The Forgotten Crypt"
    hero.quest_flags = {
        "green_hand_campaign_complete": True,
        "echo_ward_quest_offered": True,
        FLAG_ACCEPTED: True,
    }
    game.skill_check = lambda character, skill, dc: (
        type("R", (), {"total": 20, "natural": 18, "modifier": 2})(),
        True,
        "",
    )
    game.resolve_action(hero, "study the Echo Ward", None)
    assert hero.quest_flags.get(FLAG_STUDIED)
    game.resolve_action(hero, "disarm the glyph trap", None)
    assert hero.quest_flags.get("echo_ward_trap_disarmed")
    game.resolve_action(hero, "bind the Echo Ward", None)
    assert hero.quest_flags.get("echo_ward_bound")
    assert hero.quest_flags.get(FLAG_COMPLETE)


def test_accept_echo_ward_from_caldus():
    game = GameEngine(random.Random(2))
    hero = game.create_character(1, "Ask", "human", "wizard")
    hero.location = "The Shrine of the Forgotten"
    hero.quest_flags = {
        "green_hand_campaign_complete": True,
        "echo_ward_quest_offered": True,
    }
    game.resolve_action(hero, "talk to Caldus about the Echo Ward", None)
    assert hero.quest_flags.get(FLAG_ACCEPTED)
