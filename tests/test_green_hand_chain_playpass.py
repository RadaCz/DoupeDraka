"""Engine fixture integration for Wharf → Camp → River → Green Hand coda.

Teleports locations and forces skill checks — not a Mini App E2E playpass.
UI coverage: frontend/e2e/green-hand-adventure-ui.spec.ts.
"""

from __future__ import annotations

import random

from app.engine.quests import main_quest_step_id
from app.engine.service import GameEngine


def _force_skill_success(game: GameEngine):
    game.skill_check = lambda character, skill, dc: (
        type("R", (), {"total": 20, "natural": 18, "modifier": 2})(),
        True,
        "",
    )


def test_wharf_camp_river_coda_quiet_playpass():
    game = GameEngine(random.Random(17))
    hero = game.create_character(1, "Chain", "human", "rogue")
    hero.level = 3
    hero.hp = 30
    hero.max_hp = 30
    hero.gold = 80
    hero.location = "The Broken Moon Wharf"
    hero.quest_flags = {
        "chapter_one_complete": True,
        "caldus_warden_victory_reported": True,
        "green_hand_quest_accepted": True,
        "green_hand_quest_complete": True,
        "green_hand_courier_met": True,
        "green_hand_north_yard_known": True,
        "green_hand_adventure_complete": True,
        "green_hand_vex_bought_off": True,
        "green_hand_customer_rate": True,
        "broken_moon_wharf_known": True,
        "mc_helped_bandit": True,
    }
    _force_skill_success(game)

    game.resolve_action(hero, "pay Sera crate hush gold", None)
    assert hero.quest_flags.get("broken_moon_wharf_complete")
    assert hero.quest_flags.get("green_hand_camp_fallout_known")
    assert main_quest_step_id(hero.quest_flags) == "green_hand_camp_fallout_complete"

    hero.location = "The Bandit Camp"
    game.resolve_action(hero, "pay camp heat gold", None)
    assert hero.quest_flags.get("green_hand_camp_fallout_complete")
    assert hero.quest_flags.get("river_brass_scavenge_known")
    assert main_quest_step_id(hero.quest_flags) == "river_brass_scavenge_complete"

    hero.location = "The Underground River"
    game.resolve_action(hero, "pay the scavengers off", None)
    assert hero.quest_flags.get("river_brass_scavenge_complete")
    assert hero.quest_flags.get("green_hand_coda_ready")
    assert main_quest_step_id(hero.quest_flags) == "green_hand_campaign_complete"

    # Story XP may open ASI — clear so coda talk is not gated (fixture, not play).
    if hero.pending_ability_score_improvement:
        game.resolve_action(hero, "improve strength and dexterity", None)
        hero.pending_ability_score_improvement = False

    hero.location = "The Shrine of the Forgotten"
    game.resolve_action(hero, "talk to Caldus about ending the Green Hand brass war", None)
    assert hero.quest_flags.get("green_hand_campaign_complete")
    assert hero.quest_flags.get("echo_ward_quest_offered")
    # Quiet pay/hush path must leave quiet favor (not steel heat).
    assert hero.quest_flags.get("green_hand_lasting_quiet_favor")
    assert not hero.quest_flags.get("green_hand_lasting_steel_heat")
    assert any("healing potion" in str(i).casefold() for i in hero.inventory)
    assert main_quest_step_id(hero.quest_flags) == "echo_ward_quest_accepted"


def test_price_inquiry_does_not_spend_wharf_hush():
    game = GameEngine(random.Random(3))
    hero = game.create_character(1, "Ask", "human", "fighter")
    hero.gold = 40
    hero.location = "The Broken Moon Wharf"
    hero.quest_flags = {
        "broken_moon_wharf_known": True,
        "green_hand_customer_rate": True,
        "green_hand_vex_bought_off": True,
    }
    before = hero.gold
    result, _ = game.resolve_action(hero, "how much is the crate hush", None)
    assert hero.gold == before
    assert not hero.quest_flags.get("broken_moon_sera_bought")
    assert not result.state_changed
    assert any("gp" in e.casefold() for e in result.events)


def test_persuade_vex_one_shot_blocks_retry():
    game = GameEngine(random.Random(7))
    hero = game.create_character(1, "Yard", "human", "bard")
    hero.location = "The North Brass Yard"
    hero.quest_flags = {"green_hand_north_yard_known": True}
    game.skill_check = lambda character, skill, dc: (
        type("R", (), {"total": 2, "natural": 1, "modifier": 0})(),
        False,
        "",
    )
    game.resolve_action(hero, "persuade Vex to stand down", None)
    assert hero.quest_flags.get("green_hand_vex_persuade_failed")
    result, _ = game.resolve_action(hero, "persuade Vex to stand down", None)
    assert not result.state_changed
    assert any("already refused" in e.casefold() for e in result.events)


def test_persuade_sera_one_shot_blocks_retry():
    game = GameEngine(random.Random(5))
    hero = game.create_character(1, "Retry", "human", "bard")
    hero.location = "The Broken Moon Wharf"
    hero.quest_flags = {"broken_moon_wharf_known": True}
    game.skill_check = lambda character, skill, dc: (
        type("R", (), {"total": 2, "natural": 1, "modifier": 0})(),
        False,
        "",
    )
    game.resolve_action(hero, "persuade Sera to release the crate", None)
    assert hero.quest_flags.get("broken_moon_sera_persuade_failed")
    result, _ = game.resolve_action(hero, "persuade Sera to release the crate", None)
    assert not result.state_changed
    assert any("already refused" in e.casefold() for e in result.events)
