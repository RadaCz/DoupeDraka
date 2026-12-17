"""Bandit Camp Green Hand fallout after Broken Moon Wharf."""

from __future__ import annotations

import random

from app.engine.bandit_camp_fallout import (
    CAMP,
    FLAG_FALLOUT_COMPLETE,
    FLAG_FALLOUT_DEAL,
    FLAG_FALLOUT_KNOWN,
    FLAG_FALLOUT_PAID,
    fallout_payoff_gp,
    persuade_fallout_dc,
)
from app.engine.quests import main_quest_step_id
from app.engine.service import GameEngine
from app.engine.srd_chapter_one_facts import FLAG_MC_HELPED_BANDIT


def _camp_ready(game: GameEngine, *, mercy: bool = True, heat: bool = False):
    hero = game.create_character(1, "Camp", "human", "fighter")
    hero.level = 3
    hero.hp = 36
    hero.max_hp = 36
    hero.gold = 40
    hero.location = CAMP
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
        FLAG_FALLOUT_KNOWN: True,
        "broken_moon_sera_bought": True,
    }
    if mercy:
        hero.quest_flags[FLAG_MC_HELPED_BANDIT] = True
    if heat:
        hero.quest_flags["broken_moon_sera_defeated"] = True
        hero.quest_flags["soft_ledger_cut_heat"] = True
        hero.quest_flags.pop(FLAG_MC_HELPED_BANDIT, None)
        hero.quest_flags.pop("broken_moon_sera_bought", None)
    return hero


def test_wharf_complete_opens_camp_fallout():
    game = GameEngine(random.Random(3))
    hero = game.create_character(1, "Pier", "human", "rogue")
    hero.level = 3
    hero.gold = 40
    hero.location = "The Broken Moon Wharf"
    hero.quest_flags = {
        "chapter_one_complete": True,
        "caldus_warden_victory_reported": True,
        "green_hand_quest_accepted": True,
        "green_hand_quest_complete": True,
        "green_hand_courier_met": True,
        "green_hand_north_yard_known": True,
        "green_hand_adventure_complete": True,
        "broken_moon_wharf_known": True,
        "green_hand_customer_rate": True,
        "green_hand_vex_bought_off": True,
    }
    game.resolve_action(hero, "pay Sera crate hush gold", None)
    assert hero.quest_flags.get("broken_moon_wharf_complete")
    assert hero.quest_flags.get(FLAG_FALLOUT_KNOWN)
    assert main_quest_step_id(hero.quest_flags) == "green_hand_camp_fallout_complete"


def test_mercy_deal_settles_camp():
    game = GameEngine(random.Random(5))
    hero = _camp_ready(game, mercy=True)
    monkey_dc = persuade_fallout_dc(hero.quest_flags)
    assert monkey_dc <= 11
    # Force success via high CHA-ish: skill_check uses engine RNG — seed + mercy DC should pass often;
    # patch for determinism.
    game.skill_check = lambda character, skill, dc: (
        type("R", (), {"total": 20, "natural": 18, "modifier": 2})(),
        True,
        "",
    )
    before = hero.gold
    result, _ = game.resolve_action(hero, "negotiate a deal about the Green Hand brass", None)
    assert hero.quest_flags.get(FLAG_FALLOUT_DEAL)
    assert hero.quest_flags.get(FLAG_FALLOUT_COMPLETE)
    assert hero.quest_flags.get("river_brass_scavenge_known")
    assert hero.gold == before + 10
    assert main_quest_step_id(hero.quest_flags) == "river_brass_scavenge_complete"
    assert any("deal" in e.casefold() or "share" in e.casefold() for e in result.events)


def test_pay_camp_heat():
    game = GameEngine(random.Random(7))
    hero = _camp_ready(game, mercy=True)
    cost = fallout_payoff_gp(hero.quest_flags)
    before = hero.gold
    game.resolve_action(hero, "pay camp heat gold", None)
    assert hero.quest_flags.get(FLAG_FALLOUT_PAID)
    assert hero.quest_flags.get(FLAG_FALLOUT_COMPLETE)
    assert hero.quest_flags.get("river_brass_scavenge_known")
    assert hero.gold == before - cost


def test_heat_path_ambushes_on_camp_arrival():
    game = GameEngine(random.Random(9))
    hero = _camp_ready(game, mercy=False, heat=True)
    hero.location = "The Goblin Market"
    result, monster = game.resolve_action(hero, "travel to The Bandit Camp", None)
    assert hero.location == CAMP
    assert hero.in_combat
    assert monster is not None
    blob = " ".join(result.events).casefold()
    assert "ambush" in blob or "trap" in blob or "steel" in blob or "second" in blob
