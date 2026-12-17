"""Echo Ward — post–Green Hand magic/crypt conflict with real SRD approaches."""

from __future__ import annotations

import random

from app.director.scene_package import build_scene_package
from app.engine.echo_ward import (
    FLAG_ACCEPTED,
    FLAG_COMPLETE,
    FLAG_STUDIED,
    ITEM_WARNING_CHARM,
)
from app.engine.economy_balance import healing_potion_price_gp
from app.engine.service import GameEngine


def _echo_hero(game: GameEngine, cls: str = "cleric"):
    hero = game.create_character(1, "Echo", "human", cls)
    hero.level = 3
    hero.location = "The Forgotten Crypt"
    hero.quest_flags = {
        "green_hand_campaign_complete": True,
        "echo_ward_quest_offered": True,
        FLAG_ACCEPTED: True,
    }
    return hero


def test_echo_ward_study_disarm_bind():
    game = GameEngine(random.Random(11))
    hero = _echo_hero(game)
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
    assert ITEM_WARNING_CHARM in hero.inventory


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


def test_mention_detect_magic_without_knowing_does_not_study():
    game = GameEngine(random.Random(3))
    hero = _echo_hero(game, "fighter")
    hero.known_spells = []
    hero.prepared_spells = []
    hero.spell_slots = {1: 2}
    before_slots = dict(hero.spell_slots)
    result, _ = game.resolve_action(hero, "study the Echo Ward with Detect Magic", None)
    assert not hero.quest_flags.get(FLAG_STUDIED)
    assert hero.spell_slots == before_slots
    assert any("do not know Detect Magic" in line for line in result.events)


def test_detect_magic_studies_and_spends_slot():
    game = GameEngine(random.Random(4))
    hero = _echo_hero(game, "wizard")
    if "Detect Magic" not in (hero.known_spells or []):
        hero.known_spells = list(hero.known_spells or []) + ["Detect Magic"]
    hero.spell_slots = {1: 2}
    pkg = build_scene_package(hero)
    assert "crypt.detect_magic_echo_ward" in {i["interaction_id"] for i in pkg["interactions"]}
    result, _ = game.resolve_action(hero, "reveal the Echo Ward with Detect Magic", None)
    assert result.state_changed
    assert hero.quest_flags.get(FLAG_STUDIED)
    assert hero.spell_slots.get(1, 0) == 1
    assert any("Detect Magic" in line for line in result.events)


def test_cast_detect_magic_studies_echo_ward():
    game = GameEngine(random.Random(7))
    hero = _echo_hero(game, "wizard")
    if "Detect Magic" not in (hero.known_spells or []):
        hero.known_spells = list(hero.known_spells or []) + ["Detect Magic"]
    hero.spell_slots = {1: 1}
    result, _ = game.resolve_action(hero, "cast Detect Magic", None)
    assert result.state_changed
    assert hero.quest_flags.get(FLAG_STUDIED)
    assert hero.spell_slots.get(1, 0) == 0
    assert result.spell_facts and result.spell_facts.get("slot_consumed") is True


def test_inquiry_does_not_study_or_disarm():
    game = GameEngine(random.Random(5))
    hero = _echo_hero(game)
    rolled = []

    def capture(character, skill, dc):
        rolled.append((skill, dc))
        return type("R", (), {"total": 20, "natural": 18, "modifier": 2})(), True, ""

    game.skill_check = capture
    game.resolve_action(hero, "what is the Echo Ward", None)
    assert not hero.quest_flags.get(FLAG_STUDIED)
    assert not rolled
    game.resolve_action(hero, "ask about the glyph trap", None)
    assert not hero.quest_flags.get("echo_ward_trap_disarmed")
    assert not rolled


def test_silence_grants_dust_and_market_heat():
    game = GameEngine(random.Random(6))
    hero = _echo_hero(game, "wizard")
    game.skill_check = lambda character, skill, dc: (
        type("R", (), {"total": 20, "natural": 18, "modifier": 2})(),
        True,
        "",
    )
    game.resolve_action(hero, "study the Echo Ward", None)
    game.resolve_action(hero, "disarm the glyph trap", None)
    base = healing_potion_price_gp(dict(hero.quest_flags))
    game.resolve_action(hero, "silence the Echo Ward", None)
    assert hero.quest_flags.get("echo_ward_silenced")
    assert "Muted brass dust" in hero.inventory
    assert healing_potion_price_gp(hero.quest_flags) == base + 3
