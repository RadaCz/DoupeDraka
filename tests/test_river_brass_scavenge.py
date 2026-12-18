"""Underground River brass scavengers after Bandit Camp fallout."""

from __future__ import annotations

import random

from app.engine.quests import main_quest_step_id
from app.engine.river_brass_scavenge import (
    FLAG_RIVER_COMPLETE,
    FLAG_RIVER_DEAL,
    FLAG_RIVER_DEAL_FAILED,
    FLAG_RIVER_KNOWN,
    RIVER,
    river_payoff_gp,
)
from app.engine.models import RollResult
from app.engine.service import GameEngine


def _river_ready(game: GameEngine, *, heat: bool = False):
    hero = game.create_character(1, "Silt", "human", "rogue")
    hero.level = 3
    hero.hp = 28
    hero.max_hp = 28
    hero.gold = 40
    hero.location = RIVER
    hero.quest_flags = {
        "chapter_one_complete": True,
        "caldus_warden_victory_reported": True,
        "green_hand_quest_accepted": True,
        "green_hand_quest_complete": True,
        "green_hand_courier_met": True,
        "green_hand_north_yard_known": True,
        "green_hand_adventure_complete": True,
        "broken_moon_wharf_known": True,
        "broken_moon_wharf_complete": True,
        "green_hand_camp_fallout_known": True,
        "green_hand_camp_fallout_complete": True,
        "green_hand_camp_fallout_deal": True,
        FLAG_RIVER_KNOWN: True,
        "mc_helped_bandit": True,
    }
    if heat:
        hero.quest_flags["green_hand_camp_fallout_fought"] = True
        hero.quest_flags.pop("green_hand_camp_fallout_deal", None)
        hero.quest_flags.pop("mc_helped_bandit", None)
    return hero


def test_camp_deal_opens_river_known():
    game = GameEngine(random.Random(3))
    hero = game.create_character(1, "Camp", "human", "fighter")
    hero.level = 3
    hero.gold = 40
    hero.location = "The Bandit Camp"
    hero.quest_flags = {
        "chapter_one_complete": True,
        "caldus_warden_victory_reported": True,
        "green_hand_quest_accepted": True,
        "green_hand_quest_complete": True,
        "green_hand_courier_met": True,
        "green_hand_north_yard_known": True,
        "green_hand_adventure_complete": True,
        "broken_moon_wharf_known": True,
        "broken_moon_wharf_complete": True,
        "green_hand_camp_fallout_known": True,
        "mc_helped_bandit": True,
    }
    game.skill_check = lambda character, skill, dc: (
        type("R", (), {"total": 20, "natural": 18, "modifier": 2})(),
        True,
        "",
    )
    game.resolve_action(hero, "negotiate a deal about the Green Hand brass", None)
    assert hero.quest_flags.get("green_hand_camp_fallout_complete")
    assert hero.quest_flags.get(FLAG_RIVER_KNOWN)
    assert main_quest_step_id(hero.quest_flags) == "river_brass_scavenge_complete"


def test_river_deal_completes():
    game = GameEngine(random.Random(5))
    hero = _river_ready(game)
    game.skill_check = lambda character, skill, dc: (
        type("R", (), {"total": 20, "natural": 18, "modifier": 2})(),
        True,
        "",
    )
    game.resolve_action(hero, "negotiate a deal about the river brass", None)
    assert hero.quest_flags.get(FLAG_RIVER_DEAL)
    assert hero.quest_flags.get(FLAG_RIVER_COMPLETE)
    assert hero.quest_flags.get("green_hand_coda_ready")
    assert main_quest_step_id(hero.quest_flags) == "green_hand_campaign_complete"


def test_bargain_failure_then_short_gold_pay_blocked(monkeypatch):
    game = GameEngine(random.Random(31))
    hero = _river_ready(game)
    hero.gold = 4
    cost = river_payoff_gp(hero.quest_flags)

    monkeypatch.setattr(
        game,
        "skill_check",
        lambda *_a, **_k: (RollResult("1d20", (2,), 0, 2), False, ""),
    )
    fail, _ = game.resolve_action(hero, "negotiate a deal about the river brass", None)
    assert fail.state_changed
    assert hero.quest_flags.get(FLAG_RIVER_DEAL_FAILED)

    pay, _ = game.resolve_action(hero, "pay the scavengers off", None)
    assert not pay.state_changed
    assert hero.gold == 4
    assert not hero.quest_flags.get(FLAG_RIVER_COMPLETE)
    assert str(cost) in " ".join(pay.events)


def test_heat_path_ambushes_on_river_arrival():
    game = GameEngine(random.Random(9))
    hero = _river_ready(game, heat=True)
    hero.location = "The Sunken Corridor"
    result, monster = game.resolve_action(hero, "travel to The Underground River", None)
    assert hero.location == RIVER
    assert hero.in_combat
    assert monster is not None
    blob = " ".join(result.events).casefold()
    assert "ambush" in blob or "trap" in blob or "scavenger" in blob or "silt" in blob
