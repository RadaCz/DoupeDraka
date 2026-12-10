"""Mara's secured ferry softens Nib — living NPC waterway knowledge → Market options."""

from dataclasses import asdict

from app.db import decode_character_state, encode_character_state
from app.director.chapter_one_catalog import build_available_interactions
from app.engine.economy_balance import (
    HEALING_POTION_PRICE_GP,
    WATERWAY_SAFE_ROUTE_DISCOUNT_GP,
    healing_potion_price_gp,
)
from app.engine.service import GameEngine


def test_secured_ferry_softens_nib_potion_price():
    flags = {"river_chain_secured": True}
    assert healing_potion_price_gp(flags) == HEALING_POTION_PRICE_GP - WATERWAY_SAFE_ROUTE_DISCOUNT_GP


def test_waterway_discount_clears_after_chapter():
    flags = {"river_chain_secured": True, "chapter_one_complete": True}
    assert healing_potion_price_gp(flags) == HEALING_POTION_PRICE_GP


def test_nib_talk_names_mara_ferry_price():
    game = GameEngine()
    hero = game.create_character(1, "Hero", "human", "fighter")
    hero.location = "The Goblin Market"
    hero.quest_flags["river_chain_secured"] = True
    hero.quest_flags["bell_quest_complete"] = True
    talk, _ = game.resolve_action(hero, "talk to Nib", None)
    blob = " ".join(talk.events).casefold()
    assert "mara" in blob or "ferry" in blob or "waterway" in blob
    assert str(HEALING_POTION_PRICE_GP - WATERWAY_SAFE_ROUTE_DISCOUNT_GP) in " ".join(talk.events)


def test_caldus_echoes_mara_ferry_to_market():
    game = GameEngine()
    hero = game.create_character(1, "Hero", "human", "cleric")
    hero.location = "The Shrine of the Forgotten"
    hero.quest_flags["river_chain_secured"] = True
    talk, _ = game.resolve_action(hero, "talk to Caldus", None)
    blob = " ".join(talk.events).casefold()
    assert "mara" in blob or "ferry" in blob
    assert "nib" in blob or "market" in blob or "potion" in blob


def test_mara_points_at_nib_after_ferry_secured():
    game = GameEngine()
    hero = game.create_character(1, "Hero", "human", "rogue")
    hero.location = "The Sunken Corridor"
    hero.quest_flags["mara_warned"] = True
    hero.quest_flags["heard_waterway_danger"] = True
    hero.quest_flags["river_chain_secured"] = True
    talk, _ = game.resolve_action(hero, "talk to Mara", None)
    blob = " ".join(talk.events).casefold()
    assert "nib" in blob or "potion" in blob or "market" in blob


def test_corridor_offers_market_travel_after_ferry():
    game = GameEngine()
    hero = game.create_character(1, "Hero", "human", "rogue")
    hero.location = "The Sunken Corridor"
    hero.quest_flags["river_chain_secured"] = True
    ids = {ix["interaction_id"] for ix in build_available_interactions(hero)}
    assert "corridor.seek_safer_waterway_prices" in ids


def test_waterway_price_survives_reload():
    game = GameEngine()
    hero = game.create_character(1, "Save", "human", "fighter")
    hero.quest_flags["river_chain_secured"] = True
    price = healing_potion_price_gp(hero.quest_flags)
    restored = decode_character_state(encode_character_state(asdict(hero)))
    assert healing_potion_price_gp(restored["quest_flags"]) == price
    assert price == HEALING_POTION_PRICE_GP - WATERWAY_SAFE_ROUTE_DISCOUNT_GP


def test_buy_potion_at_waterway_price():
    game = GameEngine()
    hero = game.create_character(1, "Buyer", "human", "fighter")
    hero.location = "The Goblin Market"
    hero.quest_flags["river_chain_secured"] = True
    price = healing_potion_price_gp(hero.quest_flags)
    hero.gold = price
    buy, _ = game.resolve_action(hero, "buy healing potion", None)
    assert buy.state_changed
    assert hero.gold == 0
