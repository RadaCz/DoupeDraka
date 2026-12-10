"""Ekonomika krok 5 — Mini App nib_shop_offers payload matches engine prices."""

from __future__ import annotations

from app.api import character_api_payload
from app.engine.economy_balance import (
    BANDIT_REFUSE_POTION_SURCHARGE_GP,
    HEALING_POTION_PRICE_GP,
    SHORTSWORD_PLUS_ONE_PRICE_GP,
    healing_potion_price_gp,
    shortsword_plus_one_price_gp,
)
from app.engine.service import GameEngine
from app.engine.shop import nib_shop_offers_for_character

MARKET = "The Goblin Market"
BANDIT = "The Bandit Camp"


def _market_hero(gold: int = 200):
    game = GameEngine()
    hero = game.create_character(1, "Buyer", "human", "fighter")
    hero.location = MARKET
    hero.gold = gold
    return game, hero


def test_nib_shop_offers_base_catalog_prices():
    _, hero = _market_hero()
    offers = nib_shop_offers_for_character(hero)
    buy_keys = {row["listing_key"] for row in offers if row["kind"] == "buy"}
    assert buy_keys == {"healing_potion", "shortsword_plus_1"}
    potion = next(row for row in offers if row["listing_key"] == "healing_potion")
    blade = next(row for row in offers if row["listing_key"] == "shortsword_plus_1")
    assert potion["price_gp"] == HEALING_POTION_PRICE_GP
    assert blade["price_gp"] == SHORTSWORD_PLUS_ONE_PRICE_GP
    assert potion["action"] == "buy healing potion"
    assert blade["action"] == "buy shortsword +1"


def test_character_api_payload_exposes_nib_shop_offers_at_market():
    _, hero = _market_hero(gold=HEALING_POTION_PRICE_GP - 1)
    payload = character_api_payload(hero)
    assert "nib_shop_offers" in payload
    potion = next(row for row in payload["nib_shop_offers"] if row["listing_key"] == "healing_potion")
    assert potion["price_gp"] == healing_potion_price_gp(hero.quest_flags)
    assert potion["afford"] is False


def test_refuse_heat_surcharge_visible_in_shop_offers():
    game = GameEngine()
    hero = game.create_character(1, "Refuse", "human", "fighter")
    hero.location = BANDIT
    hero.quest_flags["bandit_bounty_read"] = True
    game.resolve_action(hero, "ignore the wounded bandit", None)
    game.resolve_action(hero, "search the bloodstained scrap", None)
    game.resolve_action(hero, f"travel to {MARKET}", None)
    hero.gold = 500
    payload = character_api_payload(hero)
    potion = next(row for row in payload["nib_shop_offers"] if row["listing_key"] == "healing_potion")
    expected = HEALING_POTION_PRICE_GP + BANDIT_REFUSE_POTION_SURCHARGE_GP
    assert potion["price_gp"] == expected
    blade = next(row for row in payload["nib_shop_offers"] if row["listing_key"] == "shortsword_plus_1")
    assert blade["price_gp"] == shortsword_plus_one_price_gp(hero.quest_flags)


def test_sell_offer_uses_engine_sellback_gp():
    _, hero = _market_hero()
    hero.inventory.append("shortsword")
    offers = nib_shop_offers_for_character(hero)
    sell = next(row for row in offers if row["kind"] == "sell" and row["listing_key"] == "shortsword")
    assert sell["price_gp"] == 5
    assert sell["action"] == "sell shortsword"