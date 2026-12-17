"""Post–Chapter One Green Hand / Moonbroken Landing adventure beat."""

import random

import pytest

from app.engine.green_hand_arc import (
    FLAG_QUEST_ACCEPTED,
    FLAG_QUEST_COMPLETE,
    FLAG_TOLL_PAID,
    FLAG_TOLL_PERSUADED,
    LANDING,
    persuasion_dc,
)
from app.engine.locations import LOCATIONS, travel_allowed
from app.engine.models import RollResult
from app.engine.quests import main_quest_step_id
from app.engine.service import GameEngine


def _hero_after_ch1_coda(game: GameEngine):
    hero = game.create_character(
        1,
        "Arin",
        "human",
        "fighter",
        abilities={
            "strength": 14,
            "dexterity": 12,
            "constitution": 12,
            "intelligence": 10,
            "wisdom": 10,
            "charisma": 16,
        },
    )
    hero.level = 3
    hero.location = "The Shrine of the Forgotten"
    hero.quest_flags = {
        "chapter_one_complete": True,
        "caldus_warden_victory_reported": True,
        "vault_unlocked": True,
        "bell_quest_complete": True,
    }
    hero.gold = 20
    return hero


def test_moonbroken_landing_in_graph():
    assert LANDING in LOCATIONS
    assert LANDING in LOCATIONS["The Goblin Market"].connections
    assert "The Goblin Market" in LOCATIONS[LANDING].connections


def test_landing_requires_warden_report():
    assert not travel_allowed(LANDING, {"chapter_one_complete": True})
    assert travel_allowed(LANDING, {"caldus_warden_victory_reported": True})


def test_persuasion_dc_uses_chapter_one_residue():
    assert persuasion_dc({"mc_helped_wounded_bandit": True}) == 11
    assert persuasion_dc({"mc_abandoned_prisoner": True}) == 16
    assert persuasion_dc({}) == 14


def test_accept_quest_and_pay_toll(monkeypatch):
    game = GameEngine(random.Random(1))
    hero = _hero_after_ch1_coda(game)
    assert main_quest_step_id(hero.quest_flags) == "green_hand_quest_accepted"

    result, _ = game.resolve_action(hero, "ask Caldus about the green hand tolls", None)
    assert result.state_changed
    assert hero.quest_flags.get(FLAG_QUEST_ACCEPTED)
    assert main_quest_step_id(hero.quest_flags) == "green_hand_quest_complete"

    hop, _ = game.resolve_action(hero, "travel to The Goblin Market", None)
    assert hop.state_changed
    assert hero.location == "The Goblin Market"
    travel, _ = game.resolve_action(hero, "travel to The Moonbroken Landing", None)
    assert hero.location == LANDING
    assert travel.state_changed

    survey, _ = game.resolve_action(hero, "survey the area", None)
    assert hero.quest_flags.get("moonbroken_landing_surveyed")
    assert survey.state_changed

    pay, _ = game.resolve_action(hero, "pay the green hand toll", None)
    assert pay.state_changed
    assert hero.quest_flags.get(FLAG_TOLL_PAID)
    assert hero.quest_flags.get(FLAG_QUEST_COMPLETE)
    assert hero.gold == 12
    assert main_quest_step_id(hero.quest_flags) is None


def test_persuade_toll_with_bandit_mercy(monkeypatch):
    game = GameEngine(random.Random(2))
    hero = _hero_after_ch1_coda(game)
    hero.quest_flags["mc_helped_wounded_bandit"] = True
    hero.quest_flags[FLAG_QUEST_ACCEPTED] = True
    hero.location = LANDING

    monkeypatch.setattr(
        game,
        "skill_check",
        lambda _hero, _skill, _dc: (RollResult("1d20", (15,), 0, 15), True, ""),
    )
    result, _ = game.resolve_action(hero, "persuade Rell to drop the toll", None)
    assert result.state_changed
    assert hero.quest_flags.get(FLAG_TOLL_PERSUADED)
    assert hero.quest_flags.get(FLAG_QUEST_COMPLETE)


def test_scene_package_at_landing():
    from app.director.scene_package import build_scene_package

    game = GameEngine(random.Random(3))
    hero = _hero_after_ch1_coda(game)
    hero.quest_flags[FLAG_QUEST_ACCEPTED] = True
    hero.location = LANDING
    package = build_scene_package(hero)
    assert package is not None
    assert package["location_id"] == LANDING
    ids = {row["interaction_id"] for row in package["interactions"]}
    assert "landing.persuade_rell" in ids
    assert "landing.pay_toll" in ids
    assert "landing.cut_toll_rope" in ids
    gates = package["quest_context"].get("chapter_one_travel_gates") or {}
    assert gates.get(LANDING, {}).get("allowed") is True


def test_fight_toll_completes_on_victory():
    game = GameEngine(random.Random(4))
    hero = _hero_after_ch1_coda(game)
    hero.quest_flags[FLAG_QUEST_ACCEPTED] = True
    hero.location = LANDING
    hero.hp = 40
    hero.max_hp = 40

    start, monster = game.resolve_action(hero, "cut the toll rope", None)
    assert start.state_changed
    assert hero.in_combat
    assert monster is not None
    assert hero.quest_flags.get("green_hand_toll_fought")

    monster.hp = 0
    events: list[str] = []
    game._on_monster_killed_in_combat(hero, monster, events)
    assert hero.quest_flags.get(FLAG_QUEST_COMPLETE)
    assert any("Quest complete" in line or "false toll" in line.casefold() for line in events)


def test_caldus_follow_up_names_green_hand_road():
    game = GameEngine(random.Random(5))
    hero = _hero_after_ch1_coda(game)
    result, _ = game.resolve_action(hero, "talk to Caldus", None)
    joined = " ".join(result.events).casefold()
    assert "green hand" in joined or "moonbroken" in joined
