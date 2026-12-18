"""Integrated Green Hand adventure: chips → Soft Ledger intel → Brass Yard climax."""

from __future__ import annotations

import random
from dataclasses import asdict

from app.db import decode_character_state, encode_character_state
from app.director.scene_package import build_scene_package
from app.engine.equipment import load_character_state
from app.engine.green_hand_arc import (
    FLAG_COURIER_MET,
    FLAG_NAMED_FENCE,
    FLAG_NORTH_YARD_KNOWN,
    FLAG_QUEST_COMPLETE,
    FLAG_SAFE_PASSAGE,
    FLAG_SOFT_LEDGER_READ,
    FLAG_TOLL_PAID,
    LANDING,
    SOFT_LEDGER,
)
from app.engine.green_hand_brass_yard import (
    BRASS_YARD,
    FLAG_ADVENTURE_COMPLETE,
    FLAG_CUSTOMER_RATE,
    FLAG_VEX_BOUGHT_OFF,
    FLAG_VEX_PERSUADED,
    FLAG_YARD_FIGHT_ENGAGED,
    investigate_yard_dc,
    persuade_vex_dc,
    vex_hush_gp,
)
from app.engine.models import RollResult
from app.engine.quests import main_quest_step_id
from app.engine.service import GameEngine
from app.engine.srd_chapter_one_facts import FLAG_MC_HELPED_BANDIT
from tests.campaign_natural_helpers import (
    finish_river_scavengers_natural,
    run_green_hand_evidence_spine_from_shrine,
    run_green_hand_quiet_spine_from_shrine,
)


def _play_chip(game: GameEngine, hero, interaction_id: str, monster=None):
    package = build_scene_package(hero)
    assert package is not None, hero.location
    row = next(
        (ix for ix in package["interactions"] if ix["interaction_id"] == interaction_id),
        None,
    )
    assert row is not None, f"missing chip {interaction_id} at {hero.location}"
    return game.resolve_action(hero, row["suggested_action_text"], monster)


def test_inquire_persuade_vex_does_not_roll_skill():
    game = GameEngine(random.Random(88))
    hero = game.create_character(1, "Probe", "human", "rogue")
    hero.level = 3
    hero.location = BRASS_YARD
    hero.quest_flags = {
        "chapter_one_complete": True,
        FLAG_NORTH_YARD_KNOWN: True,
        FLAG_NAMED_FENCE: True,
        FLAG_SAFE_PASSAGE: True,
    }
    rolled = []

    def capture(*_a, **_k):
        rolled.append(True)
        raise AssertionError("inquire must not roll Persuasion")

    game.skill_check = capture
    result, _ = game.resolve_action(
        hero, "can I persuade Vex to stand down", None
    )
    assert not result.state_changed
    assert not rolled
    assert "DC" in " ".join(result.events)
    assert not hero.quest_flags.get(FLAG_VEX_PERSUADED)


def test_inquire_hush_price_does_not_spend_gold():
    game = GameEngine(random.Random(9))
    hero = game.create_character(1, "Ask", "human", "fighter")
    hero.gold = 40
    hero.location = BRASS_YARD
    hero.quest_flags = {
        FLAG_NORTH_YARD_KNOWN: True,
        FLAG_CUSTOMER_RATE: True,
    }
    before = hero.gold
    result, _ = game.resolve_action(hero, "how much is Vex hush gold", None)
    assert hero.gold == before
    assert not hero.quest_flags.get(FLAG_VEX_BOUGHT_OFF)
    assert not result.state_changed
    cost = vex_hush_gp(hero.quest_flags)
    assert any(str(cost) in e for e in result.events)


def test_inquire_fight_vex_does_not_start_combat():
    game = GameEngine(random.Random(85))
    hero = game.create_character(1, "Probe", "human", "fighter")
    hero.level = 3
    hero.location = BRASS_YARD
    hero.quest_flags = {
        "chapter_one_complete": True,
        FLAG_NORTH_YARD_KNOWN: True,
        FLAG_CUSTOMER_RATE: True,
        FLAG_NAMED_FENCE: True,
    }
    result, monster = game.resolve_action(hero, "can I fight Vex in the yard", None)
    assert monster is None
    assert not result.state_changed
    assert not hero.in_combat
    assert not hero.quest_flags.get(FLAG_YARD_FIGHT_ENGAGED)
    joined = " ".join(result.events)
    assert str(vex_hush_gp(hero.quest_flags)) in joined
    assert str(persuade_vex_dc(hero.quest_flags)) in joined
    assert str(investigate_yard_dc(hero.quest_flags)) in joined
    assert "attacking or challenging him" in joined.casefold()


def test_inquire_fight_vex_class_hint_rogue():
    game = GameEngine(random.Random(86))
    hero = game.create_character(1, "Scout", "human", "rogue")
    hero.location = BRASS_YARD
    hero.quest_flags = {FLAG_NORTH_YARD_KNOWN: True}
    result, monster = game.resolve_action(hero, "can I fight Vex", None)
    assert monster is None
    joined = " ".join(result.events).casefold()
    assert "alarm" in joined or "stacks" in joined


def test_inquire_investigate_yard_does_not_roll_skill():
    game = GameEngine(random.Random(91))
    hero = game.create_character(1, "Probe", "human", "rogue")
    hero.level = 3
    hero.location = BRASS_YARD
    hero.quest_flags = {
        "chapter_one_complete": True,
        FLAG_NORTH_YARD_KNOWN: True,
        FLAG_NAMED_FENCE: True,
    }
    rolled = []

    def capture(*_a, **_k):
        rolled.append(True)
        raise AssertionError("inquire must not roll Investigation")

    game.skill_check = capture
    result, _ = game.resolve_action(
        hero, "can I investigate the yard for brass manifests", None
    )
    assert not result.state_changed
    assert not rolled
    assert "DC" in " ".join(result.events)
    assert not hero.quest_flags.get("green_hand_vex_exposed")


def test_green_hand_full_adventure_persuade_climax(monkeypatch):
    game = GameEngine(random.Random(42))
    hero = game.create_character(1, "Pilgrim", "human", "rogue")
    hero.level = 3
    hero.gold = 40
    hero.location = "The Shrine of the Forgotten"
    hero.inventory.append("Thieves' tools")
    hero.quest_flags = {
        "chapter_one_complete": True,
        "caldus_warden_victory_reported": True,
        "vault_unlocked": True,
        "bell_quest_complete": True,
        FLAG_MC_HELPED_BANDIT: True,
        "mc_freed_prisoner": True,
    }

    _play_chip(game, hero, "shrine.accept_green_hand_toll")
    game.resolve_action(hero, "travel to The Goblin Market", None)
    _play_chip(game, hero, "market.travel_moonbroken_landing")
    assert hero.location == LANDING

    # Persuade path (not pay) so named fence unlocks.
    monkeypatch.setattr(
        game,
        "skill_check",
        lambda *_a, **_k: (RollResult("1d20", (20,), 0, 20), True, ""),
    )
    _play_chip(game, hero, "landing.persuade_rell")
    assert hero.quest_flags.get(FLAG_QUEST_COMPLETE)
    assert main_quest_step_id(hero.quest_flags) == "green_hand_courier_met"

    game.resolve_action(hero, "travel to The Goblin Market", None)
    _play_chip(game, hero, "market.green_hand_courier")
    assert hero.quest_flags.get(FLAG_COURIER_MET)

    _play_chip(game, hero, "market.travel_soft_ledger_cut")
    assert hero.location == SOFT_LEDGER
    _play_chip(game, hero, "soft_ledger.read")
    assert hero.quest_flags.get(FLAG_SOFT_LEDGER_READ)
    assert hero.quest_flags.get(FLAG_NORTH_YARD_KNOWN)
    assert hero.quest_flags.get(FLAG_NAMED_FENCE)
    assert hero.quest_flags.get(FLAG_SAFE_PASSAGE)
    assert main_quest_step_id(hero.quest_flags) == "green_hand_adventure_complete"

    restored = load_character_state(
        decode_character_state(encode_character_state(asdict(hero)))
    )
    assert restored.quest_flags.get(FLAG_NORTH_YARD_KNOWN)

    # Mercy + named fence must lower Vex DC vs base.
    assert persuade_vex_dc(restored.quest_flags) < 15

    _play_chip(game, restored, "soft_ledger.travel_brass_yard")
    assert restored.location == BRASS_YARD
    assert not restored.in_combat  # no heat ambush on persuade path

    _play_chip(game, restored, "brass_yard.persuade_vex")
    assert restored.quest_flags.get(FLAG_VEX_PERSUADED)
    assert restored.quest_flags.get(FLAG_ADVENTURE_COMPLETE)
    assert restored.quest_flags.get("broken_moon_wharf_known")
    assert main_quest_step_id(restored.quest_flags) == "broken_moon_wharf_complete"


def test_green_hand_pay_path_buys_vex_hush():
    """Pay toll → Soft Ledger customer rates → hush gold ends the adventure."""
    game = GameEngine(random.Random(11))
    hero = game.create_character(1, "Coin", "human", "fighter")
    hero.level = 3
    hero.gold = 50
    hero.location = "The Shrine of the Forgotten"
    hero.quest_flags = {
        "chapter_one_complete": True,
        "caldus_warden_victory_reported": True,
        "vault_unlocked": True,
        "bell_quest_complete": True,
        FLAG_MC_HELPED_BANDIT: True,
    }

    _play_chip(game, hero, "shrine.accept_green_hand_toll")
    game.resolve_action(hero, "travel to The Goblin Market", None)
    _play_chip(game, hero, "market.travel_moonbroken_landing")
    _play_chip(game, hero, "landing.pay_toll")
    assert hero.quest_flags.get(FLAG_TOLL_PAID)
    assert hero.quest_flags.get(FLAG_QUEST_COMPLETE)

    game.resolve_action(hero, "travel to The Goblin Market", None)
    _play_chip(game, hero, "market.green_hand_courier")
    _play_chip(game, hero, "market.travel_soft_ledger_cut")
    _play_chip(game, hero, "soft_ledger.read")
    assert hero.quest_flags.get("green_hand_customer_rate")
    assert hero.quest_flags.get(FLAG_NORTH_YARD_KNOWN)
    cost = vex_hush_gp(hero.quest_flags)
    assert cost < 20  # customer rate + safe passage soften hush

    gold_before = hero.gold
    _play_chip(game, hero, "soft_ledger.travel_brass_yard")
    assert not hero.in_combat
    _play_chip(game, hero, "brass_yard.buy_hush")
    assert hero.quest_flags.get(FLAG_VEX_BOUGHT_OFF)
    assert hero.quest_flags.get(FLAG_ADVENTURE_COMPLETE)
    assert hero.quest_flags.get("broken_moon_wharf_known")
    assert hero.gold == gold_before - cost
    assert main_quest_step_id(hero.quest_flags) == "broken_moon_wharf_complete"


def test_green_hand_evidence_spine_beats_pay_gold_without_fixture_inflation():
    """Same scenes: proof, deals, and shrine payouts instead of toll/hush coin."""
    base_flags = {
        "chapter_one_complete": True,
        "caldus_warden_victory_reported": True,
        "vault_unlocked": True,
        "bell_quest_complete": True,
        FLAG_MC_HELPED_BANDIT: True,
    }

    game_proof = GameEngine(random.Random(77))
    hero_proof = game_proof.create_character(1, "Scribe", "human", "cleric")
    hero_proof.level = 3
    hero_proof.gold = 28
    hero_proof.location = "The Shrine of the Forgotten"
    hero_proof.quest_flags = dict(base_flags)
    start_proof = hero_proof.gold

    run_green_hand_evidence_spine_from_shrine(game_proof, hero_proof)

    assert hero_proof.quest_flags.get("green_hand_coda_ready")
    assert hero_proof.quest_flags.get("green_hand_vex_exposed")
    assert hero_proof.quest_flags.get("broken_moon_sera_exposed")
    assert hero_proof.quest_flags.get("river_brass_scavenge_recovered")
    assert not hero_proof.quest_flags.get("green_hand_toll_paid")
    assert not hero_proof.quest_flags.get("green_hand_vex_bought_off")
    assert not hero_proof.quest_flags.get("broken_moon_sera_bought")
    assert hero_proof.gold > start_proof
    assert main_quest_step_id(hero_proof.quest_flags) == "green_hand_campaign_complete"

    game_pay = GameEngine(random.Random(78))
    hero_pay = game_pay.create_character(1, "Coin", "human", "fighter")
    hero_pay.level = 3
    hero_pay.gold = 28
    hero_pay.location = "The Shrine of the Forgotten"
    hero_pay.quest_flags = dict(base_flags)
    pay_spine_completed = True
    try:
        run_green_hand_quiet_spine_from_shrine(game_pay, hero_pay)
        finish_river_scavengers_natural(game_pay, hero_pay)
    except AssertionError:
        pay_spine_completed = False
    assert not pay_spine_completed
    assert hero_pay.gold < hero_proof.gold


def test_heat_path_ambushes_on_yard_arrival(monkeypatch):
    game = GameEngine(random.Random(7))
    hero = game.create_character(1, "Blade", "human", "fighter")
    hero.level = 3
    hero.hp = 40
    hero.max_hp = 40
    hero.gold = 30
    hero.location = SOFT_LEDGER
    hero.quest_flags = {
        "chapter_one_complete": True,
        "caldus_warden_victory_reported": True,
        "green_hand_quest_accepted": True,
        "green_hand_quest_complete": True,
        "green_hand_toll_fought": True,
        "green_hand_courier_met": True,
        "soft_ledger_cut_heat": True,
        "green_hand_partial_intel": True,
        "green_hand_north_yard_known": True,
    }
    result, monster = game.resolve_action(hero, "travel to The North Brass Yard", None)
    assert hero.location == BRASS_YARD
    assert hero.in_combat
    assert monster is not None
    assert "ambush" in " ".join(result.events).casefold() or "trap" in " ".join(
        result.events
    ).casefold() or "heat" in " ".join(result.events).casefold()
