"""Ekonomika krok 3 — Nib shop catalog prices, afford gate, moral heat + purchase facts."""

from __future__ import annotations

from app.campaign_facts import recall_campaign_facts
from app.engine.economy_balance import (
    BANDIT_REFUSE_POTION_SURCHARGE_GP,
    FLAG_MC_BANDIT_OWED,
    FLAG_NIB_SHOP_HEALING_POTION_BOUGHT,
    FLAG_NIB_SHOP_SHORTSWORD_PLUS_1_BOUGHT,
    HEALING_POTION_PRICE_GP,
    SHORTSWORD_PLUS_ONE_PRICE_GP,
    bandit_refuse_heat_active,
    healing_potion_price_gp,
    shortsword_plus_one_price_gp,
)
from app.engine.service import GameEngine
from app.engine.shop import listing_price_for_character, shop_catalog_message

MARKET = "The Goblin Market"
BANDIT = "The Bandit Camp"
POTION_FACT = "trade:nib:healing_potion_purchased"
BLADE_FACT = "trade:nib:shortsword_plus_1_purchased"


def _market_hero(gold: int = 200):
    game = GameEngine()
    hero = game.create_character(1, "Buyer", "human", "fighter")
    hero.location = MARKET
    hero.gold = gold
    return game, hero


def test_nib_sells_healing_potion_at_catalog_base():
    _, hero = _market_hero()
    price = healing_potion_price_gp(hero.quest_flags)
    assert price == HEALING_POTION_PRICE_GP
    assert f"{price} gp" in shop_catalog_message(hero)


def test_nib_shop_rejects_when_cannot_afford():
    game, hero = _market_hero(gold=HEALING_POTION_PRICE_GP - 1)
    result, _ = game.resolve_action(hero, "buy healing potion", None)
    assert not result.state_changed
    assert str(HEALING_POTION_PRICE_GP) in " ".join(result.events)
    assert not hero.quest_flags.get(FLAG_NIB_SHOP_HEALING_POTION_BOUGHT)


def test_nib_shop_buy_records_campaign_fact_and_recall():
    game, hero = _market_hero(gold=HEALING_POTION_PRICE_GP)
    buy, _ = game.resolve_action(hero, "buy healing potion", None)
    assert buy.state_changed
    assert hero.quest_flags.get(FLAG_NIB_SHOP_HEALING_POTION_BOUGHT)
    assert any(row.get("fact_id") == POTION_FACT for row in hero.campaign_facts)
    talk, _ = game.resolve_action(hero, "talk to Nib", None)
    blob = " ".join(talk.events).casefold()
    assert "remember" in blob or "already bought" in blob or "healing potion" in blob
    recall = recall_campaign_facts(hero, location=MARKET, npc_id="nib")
    assert any(row.get("fact_id") == POTION_FACT for row in recall)


def test_refuse_heat_raises_gear_and_potion_prices_until_iou_closed():
    game = GameEngine()
    hero = game.create_character(1, "Refuse", "human", "fighter")
    hero.location = BANDIT
    hero.quest_flags["bandit_bounty_read"] = True
    game.resolve_action(hero, "ignore the wounded bandit", None)
    game.resolve_action(hero, "search the bloodstained scrap", None)
    game.resolve_action(hero, f"travel to {MARKET}", None)
    assert bandit_refuse_heat_active(hero.quest_flags)
    potion_gp = healing_potion_price_gp(hero.quest_flags)
    blade_gp = shortsword_plus_one_price_gp(hero.quest_flags)
    assert potion_gp == HEALING_POTION_PRICE_GP + BANDIT_REFUSE_POTION_SURCHARGE_GP
    assert blade_gp == SHORTSWORD_PLUS_ONE_PRICE_GP + BANDIT_REFUSE_POTION_SURCHARGE_GP
    assert str(blade_gp) in shop_catalog_message(hero)

    hero.gold = blade_gp
    buy, _ = game.resolve_action(hero, "buy shortsword +1", None)
    assert buy.state_changed
    assert hero.quest_flags.get(FLAG_NIB_SHOP_SHORTSWORD_PLUS_1_BOUGHT)
    assert any(row.get("fact_id") == BLADE_FACT for row in hero.campaign_facts)

    nib_talk, _ = game.resolve_action(hero, "talk to Nib", None)
    assert str(blade_gp) not in " ".join(nib_talk.events)


def test_bandit_mercy_owed_surcharge_on_purchase_and_nib_recall():
    game = GameEngine()
    hero = game.create_character(1, "Mercy", "human", "fighter")
    hero.location = BANDIT
    hero.inventory.append("healing potion")
    game.resolve_action(hero, "help the bandit", None)
    game.resolve_action(hero, f"travel to {MARKET}", None)
    assert hero.quest_flags.get(FLAG_MC_BANDIT_OWED)
    price = healing_potion_price_gp(hero.quest_flags)
    hero.gold = price
    game.resolve_action(hero, "buy healing potion", None)
    assert hero.gold == 0
    assert hero.quest_flags.get(FLAG_NIB_SHOP_HEALING_POTION_BOUGHT)
    from app.engine.shop import SHOP_LISTINGS

    potion_listing = next(item for item in SHOP_LISTINGS if item.key == "healing_potion")
    assert listing_price_for_character(hero, potion_listing) == price