"""Nib sell-back skeleton, inventory intent phrases, market routing regression."""

from __future__ import annotations

import pytest

from app.director.lite_interpreter import lite_interpret
from app.director.market_open_intent import classify_market_approach
from app.director.scene_package import build_scene_package
from app.engine.economy_balance import GEAR_SELLBACK_GP, HEALING_POTION_SELLBACK_GP
from app.engine.equipment import default_item_instances, equipped_weapon
from app.engine.intent import EQUIP, SHOP, USE_ITEM, parse_action_intent
from app.engine.service import GameEngine
from app.engine.shop import match_sell_listing, match_shop_listing

MARKET = "The Goblin Market"


@pytest.fixture
def market_hero():
    game = GameEngine()
    hero = game.create_character(1, "Trader", "human", "fighter")
    hero.location = MARKET
    return game, hero


def test_match_sell_and_buy_listings():
    assert match_shop_listing("buy healing potion") is not None
    assert match_sell_listing("sell healing potion to Nib") is not None
    assert match_sell_listing("sell shortsword +1") is None


def test_sell_shortsword_credits_gold_and_debits_inventory(market_hero):
    game, hero = market_hero
    hero.inventory = ["shortsword", "mace"]
    hero.item_instances = default_item_instances(hero.inventory)
    before_gold = hero.gold
    result, _ = game.resolve_action(hero, "sell shortsword", None)
    assert result.state_changed
    assert hero.gold == before_gold + GEAR_SELLBACK_GP["shortsword"]
    assert "shortsword" not in [i.casefold() for i in hero.inventory]
    assert "mace" in [i.casefold() for i in hero.inventory]


def test_sell_potion_credits_gold_and_debits_inventory(market_hero):
    game, hero = market_hero
    hero.inventory = ["healing potion"]
    hero.item_instances = default_item_instances(hero.inventory)
    before_gold = hero.gold
    result, _ = game.resolve_action(hero, "sell healing potion", None)
    assert result.state_changed
    assert hero.gold == before_gold + HEALING_POTION_SELLBACK_GP
    assert "healing potion" not in [i.casefold() for i in hero.inventory]


def test_sell_without_stock_does_not_mutate(market_hero):
    game, hero = market_hero
    before_gold = hero.gold
    result, _ = game.resolve_action(hero, "sell healing potion", None)
    assert not result.state_changed
    assert hero.gold == before_gold


@pytest.mark.parametrize(
    "phrase,kind",
    [
        ("drink my healing potion", USE_ITEM),
        ("use the healing potion", USE_ITEM),
        ("sell my potion to Nib", SHOP),
        ("buy a cheaper healing potion", SHOP),
        ("wear my mace", EQUIP),
    ],
)
def test_parse_ch1_inventory_and_shop_phrases(phrase, kind):
    assert parse_action_intent(phrase).kind == kind


def test_market_classifier_skips_buy_and_sell_transactions():
    assert classify_market_approach("buy a cheaper healing potion") is None
    assert classify_market_approach("sell healing potion to Nib") is None
    assert classify_market_approach("Negotiate a cheaper healing potion with Nib.") == "potion_discount"


def test_lite_shop_at_market_not_narrative_only_false_positive():
    game = GameEngine()
    hero = game.create_character(1, "M", "human", "rogue")
    hero.location = MARKET
    hero.quest_flags["bell_quest_accepted"] = True
    pkg = build_scene_package(hero)
    proposal = lite_interpret("buy a cheaper healing potion from Nib", pkg, language="en")
    assert proposal is not None
    assert not proposal.narrative_only
    assert proposal.intent_kind == SHOP


def test_lite_drink_potion_not_narrative_only():
    game = GameEngine()
    hero = game.create_character(1, "H", "human", "cleric")
    hero.location = "The Whispering Cellar"
    pkg = build_scene_package(hero)
    proposal = lite_interpret("drink my healing potion", pkg, language="en", inventory=["healing potion"])
    assert proposal is not None
    assert not proposal.narrative_only
    assert proposal.intent_kind == USE_ITEM


def test_wear_weapon_equips(market_hero):
    game, hero = market_hero
    hero.inventory = ["shortsword", "mace"]
    hero.item_instances = default_item_instances(hero.inventory)
    result, _ = game.resolve_action(hero, "wear mace", None)
    assert result.state_changed
    assert equipped_weapon(hero).key == "mace"