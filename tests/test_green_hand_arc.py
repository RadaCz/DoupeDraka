"""Post–Chapter One Green Hand / Moonbroken Landing adventure beat."""

import random

import pytest

from app.engine.green_hand_arc import (
    FLAG_COURIER_MET,
    FLAG_LANDING_SURVEYED,
    FLAG_QUEST_ACCEPTED,
    FLAG_QUEST_COMPLETE,
    FLAG_SOFT_LEDGER_READ,
    FLAG_TOLL_FIGHT_ENGAGED,
    FLAG_TOLL_FLED,
    FLAG_TOLL_FOUGHT,
    FLAG_TOLL_PAID,
    FLAG_TOLL_PERSUADE_FAILED,
    FLAG_TOLL_PERSUADED,
    LANDING,
    SOFT_LEDGER,
    TOLL_GOLD_GP,
    persuasion_dc,
)
from app.engine.locations import LOCATIONS, travel_allowed
from app.engine.models import RollResult
from app.engine.quests import main_quest_step_id
from app.engine.service import GameEngine
from app.engine.srd_chapter_one_facts import FLAG_MC_HELPED_BANDIT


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
    assert SOFT_LEDGER in LOCATIONS
    assert SOFT_LEDGER in LOCATIONS["The Goblin Market"].connections


def test_landing_requires_warden_report():
    assert not travel_allowed(LANDING, {"chapter_one_complete": True})
    assert travel_allowed(LANDING, {"caldus_warden_victory_reported": True})
    assert not travel_allowed(SOFT_LEDGER, {"green_hand_quest_complete": True})
    assert travel_allowed(SOFT_LEDGER, {"green_hand_courier_met": True})


def test_persuasion_dc_uses_authoritative_helped_bandit_flag():
    assert persuasion_dc({FLAG_MC_HELPED_BANDIT: True}) == 11
    assert persuasion_dc({"mc_helped_wounded_bandit": True}) == 14  # wrong flag — no mercy DC
    assert persuasion_dc({"mc_abandoned_prisoner": True}) == 16
    assert persuasion_dc({}) == 14


def test_moonbroken_cz_survey_free_text():
    """Representative CZ free-text agency at the landing (no per-class matrix)."""
    game = GameEngine(random.Random(3))
    hero = _hero_after_ch1_coda(game)
    hero.quest_flags[FLAG_QUEST_ACCEPTED] = True
    hero.location = LANDING
    result, _ = game.resolve_action(
        hero,
        "prohlédni si přístaviště a hledej stopy po falešných výběrech",
        None,
    )
    assert result.state_changed
    assert hero.quest_flags.get(FLAG_LANDING_SURVEYED)
    assert any("toll" in line.casefold() or "mýt" in line.casefold() for line in result.events)


def test_accept_quest_and_pay_toll():
    game = GameEngine(random.Random(1))
    hero = _hero_after_ch1_coda(game)
    assert main_quest_step_id(hero.quest_flags) == "green_hand_quest_accepted"

    result, _ = game.resolve_action(hero, "ask Caldus about the green hand tolls", None)
    assert result.state_changed
    assert hero.quest_flags.get(FLAG_QUEST_ACCEPTED)

    hop, _ = game.resolve_action(hero, "travel to The Goblin Market", None)
    assert hop.state_changed
    travel, _ = game.resolve_action(hero, "travel to The Moonbroken Landing", None)
    assert hero.location == LANDING
    assert travel.state_changed

    # Price inquiry must not spend gold.
    ask, _ = game.resolve_action(hero, "ask about the toll price", None)
    assert not ask.state_changed
    assert hero.gold == 20
    assert "8 gp" in " ".join(ask.events)

    # Bare "gold" is not payment consent.
    bare, _ = game.resolve_action(hero, "gold", None)
    assert not hero.quest_flags.get(FLAG_TOLL_PAID)

    pay, _ = game.resolve_action(hero, "pay the green hand toll", None)
    assert pay.state_changed
    assert hero.quest_flags.get(FLAG_TOLL_PAID)
    assert hero.quest_flags.get(FLAG_QUEST_COMPLETE)
    assert hero.gold == 12
    assert main_quest_step_id(hero.quest_flags) == "green_hand_courier_met"


def test_inquire_persuade_does_not_roll_skill():
    game = GameEngine(random.Random(88))
    hero = _hero_after_ch1_coda(game)
    hero.quest_flags[FLAG_QUEST_ACCEPTED] = True
    hero.location = LANDING
    rolled = []

    def capture(*_a, **_k):
        rolled.append(True)
        raise AssertionError("inquire must not roll Persuasion")

    game.skill_check = capture
    result, _ = game.resolve_action(
        hero, "can I persuade Rell to drop the toll", None
    )
    assert not result.state_changed
    assert not rolled
    assert "DC" in " ".join(result.events)
    assert not hero.quest_flags.get(FLAG_TOLL_PERSUADE_FAILED)
    assert not hero.quest_flags.get(FLAG_TOLL_PERSUADED)


def test_persuade_toll_with_real_bandit_mercy(monkeypatch):
    game = GameEngine(random.Random(2))
    hero = _hero_after_ch1_coda(game)
    hero.quest_flags[FLAG_MC_HELPED_BANDIT] = True
    hero.quest_flags[FLAG_QUEST_ACCEPTED] = True
    hero.location = LANDING

    monkeypatch.setattr(
        game,
        "skill_check",
        lambda _hero, skill, dc: (
            RollResult("1d20", (12,), 0, 12),
            dc <= 11,
            "",
        ),
    )
    result, _ = game.resolve_action(hero, "persuade Rell to drop the toll", None)
    assert result.state_changed
    assert hero.quest_flags.get(FLAG_TOLL_PERSUADED)
    assert hero.quest_flags.get(FLAG_QUEST_COMPLETE)
    assert "mercy" in " ".join(result.events).casefold() or "bandit" in " ".join(
        result.events
    ).casefold()


def test_persuade_failure_blocks_retry(monkeypatch):
    game = GameEngine(random.Random(3))
    hero = _hero_after_ch1_coda(game)
    hero.quest_flags[FLAG_QUEST_ACCEPTED] = True
    hero.location = LANDING

    monkeypatch.setattr(
        game,
        "skill_check",
        lambda *_a, **_k: (RollResult("1d20", (2,), 0, 2), False, ""),
    )
    fail, _ = game.resolve_action(hero, "persuade Rell to drop the toll", None)
    assert fail.state_changed
    assert hero.quest_flags.get(FLAG_TOLL_PERSUADE_FAILED)
    assert not hero.quest_flags.get(FLAG_QUEST_COMPLETE)

    again, _ = game.resolve_action(hero, "persuade Rell to drop the toll", None)
    assert not again.state_changed
    assert "will not work again" in " ".join(again.events).casefold() or "not work" in " ".join(
        again.events
    ).casefold()


def test_persuade_failure_then_short_gold_pay_blocked_then_fight(monkeypatch):
    game = GameEngine(random.Random(31))
    hero = _hero_after_ch1_coda(game)
    hero.quest_flags[FLAG_QUEST_ACCEPTED] = True
    hero.location = LANDING
    hero.gold = 3
    hero.hp = 40
    hero.max_hp = 40

    monkeypatch.setattr(
        game,
        "skill_check",
        lambda *_a, **_k: (RollResult("1d20", (2,), 0, 2), False, ""),
    )
    fail, _ = game.resolve_action(hero, "persuade Rell to drop the toll", None)
    assert fail.state_changed
    assert hero.quest_flags.get(FLAG_TOLL_PERSUADE_FAILED)

    pay, _ = game.resolve_action(hero, "pay the green hand toll", None)
    assert not pay.state_changed
    assert hero.gold == 3
    assert not hero.quest_flags.get(FLAG_QUEST_COMPLETE)
    assert str(TOLL_GOLD_GP) in " ".join(pay.events)

    start, monster = game.resolve_action(hero, "cut the toll rope", None)
    assert start.state_changed
    assert hero.quest_flags.get(FLAG_TOLL_FIGHT_ENGAGED)
    monster.hp = 0
    events: list[str] = []
    game._on_monster_killed_in_combat(hero, monster, events)
    assert hero.quest_flags.get(FLAG_TOLL_FOUGHT)
    assert hero.quest_flags.get(FLAG_QUEST_COMPLETE)


def test_flee_after_persuade_fail_omits_retry_words(monkeypatch):
    game = GameEngine(random.Random(32))
    hero = _hero_after_ch1_coda(game)
    hero.quest_flags[FLAG_QUEST_ACCEPTED] = True
    hero.quest_flags[FLAG_TOLL_PERSUADE_FAILED] = True
    hero.location = LANDING
    hero.hp = 40
    hero.max_hp = 40

    _start, monster = game.resolve_action(hero, "cut the toll rope", None)
    assert hero.quest_flags.get(FLAG_TOLL_FIGHT_ENGAGED)
    monkeypatch.setattr(
        game,
        "ability_check",
        lambda *_a, **_k: (RollResult("1d20", (20,), 0, 20), True, ""),
    )
    flee, _ = game.resolve_action(hero, "flee", monster)
    assert flee.state_changed
    joined = " ".join(flee.events).casefold()
    assert "persuade" not in joined
    assert str(TOLL_GOLD_GP) in joined


def test_fight_engage_does_not_complete_quest_flee_keeps_open(monkeypatch):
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
    assert hero.quest_flags.get(FLAG_TOLL_FIGHT_ENGAGED)
    assert not hero.quest_flags.get(FLAG_TOLL_FOUGHT)
    assert not hero.quest_flags.get(FLAG_QUEST_COMPLETE)

    monkeypatch.setattr(
        game,
        "ability_check",
        lambda *_a, **_k: (RollResult("1d20", (20,), 0, 20), True, ""),
    )
    flee, _ = game.resolve_action(hero, "flee", monster)
    assert flee.state_changed
    assert not hero.in_combat
    assert not hero.quest_flags.get(FLAG_TOLL_FIGHT_ENGAGED)
    assert hero.quest_flags.get(FLAG_TOLL_FLED)
    assert not hero.quest_flags.get(FLAG_QUEST_COMPLETE)

    # After flee, payment still works.
    pay, _ = game.resolve_action(hero, "pay the green hand toll", None)
    assert pay.state_changed
    assert hero.quest_flags.get(FLAG_QUEST_COMPLETE)


def test_fight_victory_requires_engaged_blade():
    game = GameEngine(random.Random(5))
    hero = _hero_after_ch1_coda(game)
    hero.quest_flags[FLAG_QUEST_ACCEPTED] = True
    hero.location = LANDING
    hero.hp = 40
    hero.max_hp = 40

    start, monster = game.resolve_action(hero, "cut the toll rope", None)
    assert hero.quest_flags.get(FLAG_TOLL_FIGHT_ENGAGED)
    monster.hp = 0
    events: list[str] = []
    game._on_monster_killed_in_combat(hero, monster, events)
    assert hero.quest_flags.get(FLAG_TOLL_FOUGHT)
    assert hero.quest_flags.get(FLAG_QUEST_COMPLETE)
    assert not hero.quest_flags.get(FLAG_TOLL_FIGHT_ENGAGED)


def test_unrelated_landing_kill_does_not_complete_without_engage():
    from app.engine.encounters import build_monster

    game = GameEngine(random.Random(6))
    hero = _hero_after_ch1_coda(game)
    hero.quest_flags[FLAG_QUEST_ACCEPTED] = True
    hero.location = LANDING
    # No engage flag — random kill must not finish the toll.
    monster = build_monster("normal", "bandit")
    events: list[str] = []
    game._on_monster_killed_in_combat(hero, monster, events)
    assert not hero.quest_flags.get(FLAG_QUEST_COMPLETE)
    assert not hero.quest_flags.get(FLAG_TOLL_FOUGHT)


def test_courier_and_soft_ledger_use_persuade_path(monkeypatch):
    game = GameEngine(random.Random(7))
    hero = _hero_after_ch1_coda(game)
    hero.quest_flags[FLAG_QUEST_ACCEPTED] = True
    hero.quest_flags[FLAG_MC_HELPED_BANDIT] = True
    hero.location = LANDING
    monkeypatch.setattr(
        game,
        "skill_check",
        lambda *_a, **_k: (RollResult("1d20", (20,), 0, 20), True, ""),
    )
    game.resolve_action(hero, "persuade Rell to drop the toll", None)
    assert hero.quest_flags.get(FLAG_TOLL_PERSUADED)

    game.resolve_action(hero, "travel to The Goblin Market", None)
    courier, _ = game.resolve_action(hero, "ask about the green hand courier", None)
    assert courier.state_changed
    assert hero.quest_flags.get(FLAG_COURIER_MET)
    assert "soft ledger" in " ".join(courier.events).casefold()

    travel, _ = game.resolve_action(hero, "travel to The Soft Ledger Cut", None)
    assert travel.state_changed
    assert hero.location == SOFT_LEDGER
    read, _ = game.resolve_action(hero, "read the soft ledger", None)
    assert read.state_changed
    assert hero.quest_flags.get(FLAG_SOFT_LEDGER_READ)
    assert hero.quest_flags.get("green_hand_north_yard_known")
    assert hero.quest_flags.get("green_hand_named_fence")
    assert hero.quest_flags.get("green_hand_safe_passage")
    joined = " ".join(read.events).casefold()
    assert "brass yard" in joined or "vex" in joined


def test_scene_package_at_landing():
    from app.director.scene_package import build_scene_package

    game = GameEngine(random.Random(8))
    hero = _hero_after_ch1_coda(game)
    hero.quest_flags[FLAG_QUEST_ACCEPTED] = True
    hero.location = LANDING
    package = build_scene_package(hero)
    assert package is not None
    ids = {row["interaction_id"] for row in package["interactions"]}
    assert "landing.persuade_rell" in ids
    assert "landing.pay_toll" in ids
    assert "landing.ask_toll_price" in ids
    assert "landing.cut_toll_rope" in ids


def test_caldus_follow_up_names_green_hand_road():
    game = GameEngine(random.Random(9))
    hero = _hero_after_ch1_coda(game)
    result, _ = game.resolve_action(hero, "talk to Caldus", None)
    joined = " ".join(result.events).casefold()
    assert "green hand" in joined or "moonbroken" in joined


def test_encode_decode_preserves_green_hand_flags():
    from dataclasses import asdict

    from app.db import decode_character_state, encode_character_state
    from app.engine.equipment import load_character_state

    game = GameEngine(random.Random(10))
    hero = _hero_after_ch1_coda(game)
    hero.quest_flags[FLAG_QUEST_ACCEPTED] = True
    hero.quest_flags[FLAG_TOLL_PAID] = True
    hero.quest_flags[FLAG_QUEST_COMPLETE] = True
    hero.quest_flags[FLAG_COURIER_MET] = True
    again = load_character_state(decode_character_state(encode_character_state(asdict(hero))))
    assert again.quest_flags.get(FLAG_TOLL_PAID)
    assert again.quest_flags.get(FLAG_COURIER_MET)
