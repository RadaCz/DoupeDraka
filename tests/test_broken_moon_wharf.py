"""Broken Moon Wharf — post–Vex Green Hand continuation."""

from __future__ import annotations

import random

from app.director.green_hand_catalog import wharf_interactions
from app.engine.broken_moon_wharf import (
    FLAG_SERA_BOUGHT,
    FLAG_SERA_EXPOSED,
    FLAG_SERA_PERSUADED,
    FLAG_WHARF_COMPLETE,
    FLAG_WHARF_KNOWN,
    WHARF,
    crate_hush_gp,
    persuade_sera_dc,
)
from app.engine.green_hand_brass_yard import FLAG_ADVENTURE_COMPLETE, FLAG_VEX_BOUGHT_OFF
from app.engine.quests import chapter_one_objective_overlay, main_quest_step_id
from app.engine.service import GameEngine


def _survey_ix(loc, exhausted=False):
    return {
        "id": f"survey.{loc}",
        "label": "Survey",
        "category": "explore",
        "suggested_action_text": "survey the area",
    }


def _wharf_ready(game: GameEngine, *, heat: bool = False, customer: bool = True):
    hero = game.create_character(1, "Pier", "human", "rogue")
    hero.level = 3
    hero.hp = 28
    hero.max_hp = 28
    hero.gold = 40
    hero.location = WHARF
    hero.quest_flags = {
        "chapter_one_complete": True,
        "caldus_warden_victory_reported": True,
        "green_hand_quest_accepted": True,
        "green_hand_quest_complete": True,
        "green_hand_courier_met": True,
        "green_hand_north_yard_known": True,
        FLAG_ADVENTURE_COMPLETE: True,
        FLAG_WHARF_KNOWN: True,
        FLAG_VEX_BOUGHT_OFF: True,
        "green_hand_customer_rate": customer,
    }
    if heat:
        hero.quest_flags["green_hand_vex_defeated"] = True
        hero.quest_flags["soft_ledger_cut_heat"] = True
        hero.quest_flags.pop(FLAG_VEX_BOUGHT_OFF, None)
        hero.quest_flags.pop("green_hand_customer_rate", None)
    return hero


def test_vex_complete_opens_wharf_known_and_objective():
    game = GameEngine(random.Random(3))
    hero = game.create_character(1, "Yard", "human", "fighter")
    hero.level = 3
    hero.gold = 40
    hero.location = "The North Brass Yard"
    hero.quest_flags = {
        "chapter_one_complete": True,
        "caldus_warden_victory_reported": True,
        "green_hand_quest_accepted": True,
        "green_hand_quest_complete": True,
        "green_hand_courier_met": True,
        "green_hand_north_yard_known": True,
        "green_hand_customer_rate": True,
    }
    game.resolve_action(hero, "pay Vex hush gold", None)
    assert hero.quest_flags.get(FLAG_ADVENTURE_COMPLETE)
    assert hero.quest_flags.get(FLAG_WHARF_KNOWN)
    assert main_quest_step_id(hero.quest_flags) == "broken_moon_wharf_complete"
    overlay = chapter_one_objective_overlay(hero)
    assert overlay.get("objective_location") == WHARF


def test_inquire_crate_hush_price_does_not_spend_gold():
    game = GameEngine(random.Random(9))
    hero = _wharf_ready(game)
    cost = crate_hush_gp(hero.quest_flags)
    before = hero.gold
    result, _ = game.resolve_action(hero, "how much is Sera crate hush gold", None)
    assert hero.gold == before
    assert not hero.quest_flags.get(FLAG_SERA_BOUGHT)
    assert not result.state_changed
    assert any(str(cost) in e for e in result.events)


def test_inquire_investigate_wharf_does_not_roll_skill():
    game = GameEngine(random.Random(91))
    hero = _wharf_ready(game)
    rolled = []

    def capture(*_a, **_k):
        rolled.append(True)
        raise AssertionError("inquire must not roll Investigation")

    game.skill_check = capture
    result, _ = game.resolve_action(
        hero, "can I investigate the crate seals for broken moon wax", None
    )
    assert not result.state_changed
    assert not rolled
    assert "DC" in " ".join(result.events)
    assert not hero.quest_flags.get(FLAG_SERA_EXPOSED)


def test_inquire_persuade_sera_does_not_roll_skill():
    game = GameEngine(random.Random(88))
    hero = _wharf_ready(game)
    rolled = []

    def capture(*_a, **_k):
        rolled.append(True)
        raise AssertionError("inquire must not roll Persuasion")

    game.skill_check = capture
    result, _ = game.resolve_action(
        hero, "can I persuade Sera to release the crate", None
    )
    assert not result.state_changed
    assert not rolled
    assert "DC" in " ".join(result.events)
    assert not hero.quest_flags.get(FLAG_SERA_PERSUADED)


def test_buy_crate_hush_completes_wharf():
    game = GameEngine(random.Random(5))
    hero = _wharf_ready(game)
    cost = crate_hush_gp(hero.quest_flags)
    before = hero.gold
    result, _ = game.resolve_action(hero, "pay Sera crate hush gold", None)
    assert hero.quest_flags.get(FLAG_SERA_BOUGHT)
    assert hero.quest_flags.get(FLAG_WHARF_COMPLETE)
    assert hero.quest_flags.get("green_hand_camp_fallout_known")
    assert hero.gold == before - cost
    assert any("crate" in e.casefold() or "hush" in e.casefold() for e in result.events)
    assert main_quest_step_id(hero.quest_flags) == "green_hand_camp_fallout_complete"


def test_heat_path_ambushes_on_wharf_arrival():
    game = GameEngine(random.Random(7))
    hero = _wharf_ready(game, heat=True)
    hero.location = "The Moonbroken Landing"
    hero.quest_flags.pop("broken_moon_wharf_arrived", None)
    hero.quest_flags.pop("broken_moon_wharf_ambush_done", None)
    result, monster = game.resolve_action(hero, "travel to The Broken Moon Wharf", None)
    assert hero.location == WHARF
    assert hero.in_combat
    assert monster is not None
    blob = " ".join(result.events).casefold()
    assert "ambush" in blob or "trap" in blob or "heat" in blob or "toughs" in blob


def test_persuade_dc_drops_after_quiet_vex():
    quiet = {"green_hand_vex_persuaded": True, "green_hand_named_fence": True}
    heat = {"green_hand_vex_defeated": True, "soft_ledger_cut_heat": True}
    assert persuade_sera_dc(quiet) < persuade_sera_dc(heat)


def test_wharf_catalog_chips_when_known():
    game = GameEngine(random.Random(1))
    hero = _wharf_ready(game)
    chips = wharf_interactions(hero, survey_ix=_survey_ix)
    ids = {c.get("interaction_id") or c.get("id") for c in chips}
    assert "wharf.persuade_sera" in ids
    assert "wharf.buy_hush" in ids
    assert "wharf.investigate" in ids
    assert "wharf.fight_sera" in ids


def test_investigate_then_caldus_closes_wharf(monkeypatch):
    game = GameEngine(random.Random(11))
    hero = _wharf_ready(game)
    monkeypatch.setattr(
        game,
        "skill_check",
        lambda character, skill, dc: (
            type("R", (), {"total": 20, "natural": 20, "modifier": 0})(),
            True,
            "",
        ),
    )
    result, _ = game.resolve_action(hero, "investigate the crate seals", None)
    assert hero.quest_flags.get(FLAG_SERA_EXPOSED)
    assert not hero.quest_flags.get(FLAG_WHARF_COMPLETE)
    hero.location = "The Shrine of the Forgotten"
    result2, _ = game.resolve_action(hero, "talk to Caldus about the crate seals", None)
    assert hero.quest_flags.get(FLAG_WHARF_COMPLETE)
    assert hero.quest_flags.get("green_hand_camp_fallout_known")
    assert any("caldus" in e.casefold() or "seal" in e.casefold() for e in result2.events)
