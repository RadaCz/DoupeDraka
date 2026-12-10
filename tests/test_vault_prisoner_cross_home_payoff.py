"""Quiet free / abandon change Nib prices and Caldus heal — living NPC cross-home payoffs."""

from dataclasses import asdict

from app.db import decode_character_state, encode_character_state
from app.director.chapter_one_catalog import build_available_interactions
from app.engine.economy_balance import (
    FLAG_CALDUS_RESPECT_HEAL_USED,
    HEALING_POTION_PRICE_GP,
    VAULT_ABANDON_HEAT_SURCHARGE_GP,
    VAULT_SCRIBE_MERCY_DISCOUNT_GP,
    healing_potion_price_gp,
)
from app.engine.service import GameEngine
from app.engine.shop import shop_catalog_message


def _market_hero(**flags):
    game = GameEngine()
    hero = game.create_character(1, "Hero", "human", "fighter")
    hero.location = "The Goblin Market"
    hero.quest_flags.update(flags)
    return game, hero


def test_quiet_free_softens_nib_potion_price():
    _game, hero = _market_hero(mc_freed_prisoner=True, bell_quest_complete=True)
    assert healing_potion_price_gp(hero.quest_flags) == (
        HEALING_POTION_PRICE_GP - VAULT_SCRIBE_MERCY_DISCOUNT_GP
    )
    catalog = shop_catalog_message(hero)
    assert f"{HEALING_POTION_PRICE_GP - VAULT_SCRIBE_MERCY_DISCOUNT_GP} gp" in catalog


def test_noisy_free_grants_no_market_discount():
    _game, hero = _market_hero(
        mc_freed_prisoner=True,
        mc_freed_prisoner_noisy=True,
        bell_quest_complete=True,
    )
    assert healing_potion_price_gp(hero.quest_flags) == HEALING_POTION_PRICE_GP


def test_abandon_heats_nib_potion_price():
    _game, hero = _market_hero(mc_abandoned_prisoner=True, bell_quest_complete=True)
    assert healing_potion_price_gp(hero.quest_flags) == (
        HEALING_POTION_PRICE_GP + VAULT_ABANDON_HEAT_SURCHARGE_GP
    )


def test_prices_clear_after_chapter_complete():
    flags = {
        "mc_freed_prisoner": True,
        "chapter_one_complete": True,
    }
    assert healing_potion_price_gp(flags) == HEALING_POTION_PRICE_GP
    flags = {
        "mc_abandoned_prisoner": True,
        "chapter_one_complete": True,
    }
    assert healing_potion_price_gp(flags) == HEALING_POTION_PRICE_GP


def test_nib_talk_names_quiet_mercy_price():
    game, hero = _market_hero(mc_freed_prisoner=True, bell_quest_complete=True)
    talk, _ = game.resolve_action(hero, "talk to Nib", None)
    blob = " ".join(talk.events).casefold()
    assert "quiet" in blob or "softer" in blob or "mercy" in blob
    assert str(HEALING_POTION_PRICE_GP - VAULT_SCRIBE_MERCY_DISCOUNT_GP) in " ".join(talk.events)


def test_nib_talk_names_abandon_heat():
    game, hero = _market_hero(mc_abandoned_prisoner=True, bell_quest_complete=True)
    talk, _ = game.resolve_action(hero, "talk to Nib", None)
    blob = " ".join(talk.events).casefold()
    assert "chain" in blob or "heat" in blob or "abandon" in blob
    assert str(HEALING_POTION_PRICE_GP + VAULT_ABANDON_HEAT_SURCHARGE_GP) in " ".join(talk.events)


def test_caldus_respect_heal_blocked_while_abandoned():
    game = GameEngine()
    hero = game.create_character(1, "Cleric", "human", "cleric")
    hero.location = "The Shrine of the Forgotten"
    hero.quest_flags["mc_respected_altar"] = True
    hero.quest_flags["mc_abandoned_prisoner"] = True
    hero.hp = max(1, hero.max_hp - 5)
    before = hero.hp
    talk, _ = game.resolve_action(hero, "talk to Caldus", None)
    assert hero.hp == before
    assert not hero.quest_flags.get(FLAG_CALDUS_RESPECT_HEAL_USED)
    blob = " ".join(talk.events).casefold()
    assert "chain" in blob or "prisoner" in blob or "left" in blob


def test_caldus_respect_heal_still_works_after_quiet_free():
    game = GameEngine()
    hero = game.create_character(1, "Cleric", "human", "cleric")
    hero.location = "The Shrine of the Forgotten"
    hero.quest_flags["mc_respected_altar"] = True
    hero.quest_flags["mc_freed_prisoner"] = True
    hero.hp = max(1, hero.max_hp - 5)
    talk, _ = game.resolve_action(hero, "talk to Caldus", None)
    assert talk.state_changed
    assert hero.hp > hero.max_hp - 5
    assert hero.quest_flags.get(FLAG_CALDUS_RESPECT_HEAL_USED)


def test_corridor_offers_market_travel_after_quiet_free():
    game = GameEngine()
    hero = game.create_character(1, "Hero", "human", "rogue")
    hero.location = "The Sunken Corridor"
    hero.quest_flags["mc_freed_prisoner"] = True
    hero.quest_flags["vault_unlocked"] = True
    ids = {ix["interaction_id"] for ix in build_available_interactions(hero)}
    assert "corridor.seek_scribe_mercy_prices" in ids
    assert "corridor.follow_scribe_chalk" in ids


def test_corridor_offers_market_and_vault_after_abandon():
    game = GameEngine()
    hero = game.create_character(1, "Hero", "human", "rogue")
    hero.location = "The Sunken Corridor"
    hero.quest_flags["mc_abandoned_prisoner"] = True
    hero.quest_flags["vault_unlocked"] = True
    ids = {ix["interaction_id"] for ix in build_available_interactions(hero)}
    assert "corridor.face_abandon_market_heat" in ids
    assert "corridor.return_answering_chains" in ids


def test_quiet_mercy_price_survives_reload():
    game = GameEngine()
    hero = game.create_character(1, "Save", "human", "fighter")
    hero.location = "The Goblin Market"
    hero.quest_flags["mc_freed_prisoner"] = True
    hero.quest_flags["bell_quest_complete"] = True
    price = healing_potion_price_gp(hero.quest_flags)
    restored = decode_character_state(encode_character_state(asdict(hero)))
    assert healing_potion_price_gp(restored["quest_flags"]) == price
    assert price == HEALING_POTION_PRICE_GP - VAULT_SCRIBE_MERCY_DISCOUNT_GP


def test_buy_potion_at_quiet_mercy_price():
    game, hero = _market_hero(mc_freed_prisoner=True, bell_quest_complete=True)
    price = healing_potion_price_gp(hero.quest_flags)
    hero.gold = price
    buy, _ = game.resolve_action(hero, "buy healing potion", None)
    assert buy.state_changed
    assert hero.gold == 0
    assert any("healing potion" in item.casefold() for item in hero.inventory)
