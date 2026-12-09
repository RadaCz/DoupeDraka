"""Pass 1D — Nib ledger evidence bargaining at Goblin Market."""

from __future__ import annotations

from dataclasses import asdict

import pytest

from app.db import decode_character_state, encode_character_state
from app.director.scene_package import build_scene_package
from app.engine.bell_warden_boss import BELL_CHORUS_DC, maybe_bell_warden_phase_transition
from app.engine.chapter_one_prep import FLAG_VAULT_BRIEFED_BANDITS, FLAG_VAULT_BRIEFED_BANDITS_SPENT
from app.engine.economy_balance import (
    BANDIT_OWED_POTION_SURCHARGE_GP,
    FLAG_MC_BANDIT_OWED,
    HEALING_POTION_PRICE_GP,
    healing_potion_price_gp,
)
from app.engine.encounters import build_monster
from app.engine.models import CharacterState
from app.engine.nib_ledger_bargain import (
    FLAG_NIB_LEDGER_BARGAIN_DISCOUNT,
    FLAG_NIB_LEDGER_BARGAIN_GOLD,
    FLAG_NIB_LEDGER_BARGAIN_RESOLVED,
    FLAG_NIB_LEDGER_DISCOUNT_AVAILABLE,
    FLAG_NIB_LEDGER_DISCOUNT_CONSUMED,
    NIB_LEDGER_COMPENSATION_GP,
    NIB_LEDGER_POTION_DISCOUNT_GP,
    nib_ledger_bargain_eligible,
    try_nib_ledger_bargain,
)
from app.engine.saving_throws import SavingThrowResult
from app.engine.service import GameEngine
from app.engine.shop import shop_catalog_message

MARKET = "The Goblin Market"
LEDGER = "Shrine goods ledger"
GOLD_ACTION = "demand 5 gp compensation from Nib for the ledger"
DISCOUNT_ACTION = "negotiate a 5 gp healing potion discount with Nib"
CONFRONT = "confront Nib with the bandit ledger"


def _market_hero(**flag_overrides) -> tuple[GameEngine, CharacterState]:
    game = GameEngine()
    hero = game.create_character(1, "Hero", "human", "fighter")
    hero.location = MARKET
    hero.quest_flags["bandit_shrine_evidence"] = True
    hero.quest_flags.update(flag_overrides)
    hero.inventory.append(LEDGER)
    return game, hero


def _ui_ids(pkg: dict) -> set[str]:
    return {s["interaction_id"] for s in pkg["ui_suggestions"]}


def test_eligible_hero_sees_three_ledger_interactions():
    _, hero = _market_hero()
    pkg = build_scene_package(hero)
    ids = _ui_ids(pkg)
    assert "market.confront_ledger" in ids
    assert "market.ledger_demand_gold" in ids
    assert "market.ledger_potion_discount" in ids


@pytest.mark.parametrize(
    "mutate",
    [
        lambda h: h.quest_flags.pop("bandit_shrine_evidence", None),
        lambda h: h.inventory.clear(),
        lambda h: setattr(h, "location", "The Shrine of the Forgotten"),
        lambda h: setattr(h, "in_combat", True),
        lambda h: h.quest_flags.update({FLAG_NIB_LEDGER_BARGAIN_RESOLVED: True}),
    ],
)
def test_ineligible_hides_ledger_chips(mutate):
    _, hero = _market_hero()
    mutate(hero)
    pkg = build_scene_package(hero)
    assert "market.confront_ledger" not in _ui_ids(pkg)
    assert not nib_ledger_bargain_eligible(hero)


def test_gold_compensation_once():
    game, hero = _market_hero()
    gold0 = hero.gold
    xp0 = hero.xp
    first, _ = game.resolve_action(hero, GOLD_ACTION, None)
    assert first.state_changed
    assert hero.gold == gold0 + NIB_LEDGER_COMPENSATION_GP
    assert hero.xp == xp0
    assert LEDGER in hero.inventory
    assert hero.quest_flags.get(FLAG_NIB_LEDGER_BARGAIN_RESOLVED)
    assert hero.quest_flags.get(FLAG_NIB_LEDGER_BARGAIN_GOLD)
    second, _ = game.resolve_action(hero, GOLD_ACTION, None)
    assert not second.state_changed
    assert hero.gold == gold0 + NIB_LEDGER_COMPENSATION_GP


def test_discount_entitlement_and_consumption():
    game, hero = _market_hero()
    gold0 = hero.gold
    first, _ = game.resolve_action(hero, DISCOUNT_ACTION, None)
    assert first.state_changed
    assert hero.quest_flags.get(FLAG_NIB_LEDGER_BARGAIN_DISCOUNT)
    assert hero.quest_flags.get(FLAG_NIB_LEDGER_DISCOUNT_AVAILABLE)
    assert not hero.quest_flags.get(FLAG_NIB_LEDGER_BARGAIN_GOLD)
    assert hero.gold == gold0
    price = healing_potion_price_gp(hero.quest_flags)
    assert price == HEALING_POTION_PRICE_GP - NIB_LEDGER_POTION_DISCOUNT_GP
    hero.gold = price - 1
    fail, _ = game.resolve_action(hero, "buy healing potion", None)
    assert not fail.state_changed
    assert hero.quest_flags.get(FLAG_NIB_LEDGER_DISCOUNT_AVAILABLE)
    hero.gold = price
    ok, _ = game.resolve_action(hero, "buy healing potion", None)
    assert ok.state_changed
    assert not hero.quest_flags.get(FLAG_NIB_LEDGER_DISCOUNT_AVAILABLE)
    assert hero.quest_flags.get(FLAG_NIB_LEDGER_DISCOUNT_CONSUMED)
    assert hero.quest_flags.get(FLAG_NIB_LEDGER_BARGAIN_DISCOUNT)
    assert healing_potion_price_gp(hero.quest_flags) == HEALING_POTION_PRICE_GP


def test_surcharge_and_discount_stack():
    flags = {
        FLAG_MC_BANDIT_OWED: True,
        FLAG_NIB_LEDGER_DISCOUNT_AVAILABLE: True,
    }
    price = healing_potion_price_gp(flags)
    assert price == HEALING_POTION_PRICE_GP + BANDIT_OWED_POTION_SURCHARGE_GP - NIB_LEDGER_POTION_DISCOUNT_GP


def test_shortsword_price_unchanged():
    game, hero = _market_hero()
    hero.quest_flags[FLAG_NIB_LEDGER_DISCOUNT_AVAILABLE] = True
    hero.gold = 200
    _, _ = game.resolve_action(hero, "buy shortsword +1", None)
    assert hero.gold == 200 - 95


def test_confront_prompts_without_auto_reward():
    game, hero = _market_hero()
    gold0 = hero.gold
    result, _ = game.resolve_action(hero, CONFRONT, None)
    assert not result.state_changed
    assert hero.gold == gold0
    assert "5 gp" in " ".join(result.events)


def test_pass1c_caldus_briefing_after_nib_gold():
    game, hero = _market_hero()
    game.resolve_action(hero, GOLD_ACTION, None)
    assert LEDGER in hero.inventory
    hero.location = "The Shrine of the Forgotten"
    hero.quest_flags.update(
        {
            "bell_quest_complete": True,
            "vault_hint_given": True,
        }
    )
    caldus, _ = game.resolve_action(hero, "talk to Caldus about the bandit ledger", None)
    assert caldus.state_changed
    assert hero.quest_flags.get(FLAG_VAULT_BRIEFED_BANDITS)


def test_pass1c_bell_chorus_dc_11_after_nib_and_caldus(monkeypatch):
    game, hero = _market_hero()
    game.resolve_action(hero, GOLD_ACTION, None)
    hero.location = "The Shrine of the Forgotten"
    hero.quest_flags.update({"bell_quest_complete": True, "vault_unlocked": True})
    game.resolve_action(hero, "talk to Caldus about the bandit ledger", None)
    hero.location = "The Bell Warden's Pit"
    hero.in_combat = True
    monster = build_monster("normal", "bell_warden")
    monster.hp = 19
    hero.combatant = asdict(monster)
    captured: list = []

    def _save(_c, request):
        captured.append(request.dc)
        return SavingThrowResult(
            ability="wisdom",
            dc=request.dc,
            d20_roll=10,
            second_d20=None,
            ability_modifier=0,
            proficiency_bonus=2,
            proficient=False,
            total=10,
            modifier=0,
            success=False,
            advantage=False,
            disadvantage=False,
            source=request.source,
            source_id=request.source_id,
            lucky_note="",
            natural_1=False,
            natural_20=False,
        )

    monkeypatch.setattr(game, "resolve_saving_throw", _save)
    maybe_bell_warden_phase_transition(game, hero, monster)
    assert captured == [BELL_CHORUS_DC - 2]
    assert hero.quest_flags.get(FLAG_VAULT_BRIEFED_BANDITS_SPENT)


def test_free_text_routes_and_ambiguous_safe():
    game, hero = _market_hero()
    r1, _ = game.resolve_action(hero, "show Nib the bandit ledger", None)
    assert not r1.state_changed
    r2, _ = game.resolve_action(hero, "Prozkoumám mapu.", None)
    assert not hero.quest_flags.get(FLAG_NIB_LEDGER_BARGAIN_RESOLVED)


def test_catalog_shows_discounted_price():
    _, hero = _market_hero()
    hero.quest_flags[FLAG_NIB_LEDGER_DISCOUNT_AVAILABLE] = True
    catalog = shop_catalog_message(hero)
    assert f"{HEALING_POTION_PRICE_GP - NIB_LEDGER_POTION_DISCOUNT_GP} gp" in catalog


def test_discount_consumed_dialogue_not_gold_payment():
    game, hero = _market_hero()
    game.resolve_action(hero, DISCOUNT_ACTION, None)
    hero.gold = healing_potion_price_gp(hero.quest_flags)
    game.resolve_action(hero, "buy healing potion", None)
    blob = encode_character_state(asdict(hero))
    restored = CharacterState(**decode_character_state(blob))
    reminder, _ = game.resolve_action(restored, "confront Nib with the bandit ledger", None)
    joined = " ".join(reminder.events)
    assert "honored" in joined.lower()
    assert "paid you 5 gp" not in joined
    repeat, _ = game.resolve_action(restored, "talk to Nib about the ledger", None)
    assert "paid you 5 gp" not in " ".join(repeat.events)


def test_gold_dialogue_distinct_from_discount():
    game, hero = _market_hero()
    game.resolve_action(hero, GOLD_ACTION, None)
    reminder = try_nib_ledger_bargain(hero, "show Nib the bandit ledger")
    assert reminder is not None
    assert "5 gp" in " ".join(reminder.events)


def test_legacy_discount_consumed_without_new_flags():
    _, hero = _market_hero()
    hero.quest_flags[FLAG_NIB_LEDGER_BARGAIN_RESOLVED] = True
    hero.quest_flags.pop(FLAG_NIB_LEDGER_BARGAIN_GOLD, None)
    hero.quest_flags.pop(FLAG_NIB_LEDGER_DISCOUNT_AVAILABLE, None)
    reminder = try_nib_ledger_bargain(hero, "talk to Nib about the ledger")
    assert reminder is not None
    assert "paid you 5 gp" not in " ".join(reminder.events)


def test_flags_persist_through_encode_decode():
    _, hero = _market_hero()
    hero.quest_flags[FLAG_NIB_LEDGER_BARGAIN_RESOLVED] = True
    hero.quest_flags[FLAG_NIB_LEDGER_DISCOUNT_AVAILABLE] = True
    blob = encode_character_state(asdict(hero))
    restored = CharacterState(**decode_character_state(blob))
    assert restored.quest_flags.get(FLAG_NIB_LEDGER_BARGAIN_RESOLVED)
    assert restored.quest_flags.get(FLAG_NIB_LEDGER_DISCOUNT_AVAILABLE)