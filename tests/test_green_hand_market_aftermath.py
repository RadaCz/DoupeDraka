"""Green Hand climax changes Nib prices and Caldus/Nib recall — not text-only."""

from __future__ import annotations

import random

from app.campaign_facts import record_fact_for_quest_flag
from app.engine.economy_balance import healing_potion_price_gp
from app.engine.green_hand_brass_yard import FLAG_ADVENTURE_COMPLETE, FLAG_VEX_DEFEATED, FLAG_VEX_PERSUADED
from app.engine.economy_balance import GREEN_HAND_QUIET_DISCOUNT_GP, HEALING_POTION_PRICE_GP
from app.engine.npc_interactions import _nib_chapter_coda_lines
from app.engine.service import GameEngine


def test_quiet_vex_end_softens_nib_potion_price():
    base = healing_potion_price_gp({})
    quiet = healing_potion_price_gp(
        {
            FLAG_ADVENTURE_COMPLETE: True,
            FLAG_VEX_PERSUADED: True,
        }
    )
    assert quiet == max(0, base - 5)


def test_steel_vex_end_heats_nib_potion_price():
    base = healing_potion_price_gp({})
    steel = healing_potion_price_gp(
        {
            FLAG_ADVENTURE_COMPLETE: True,
            FLAG_VEX_DEFEATED: True,
        }
    )
    assert steel == base + 5


def test_lasting_quiet_favor_softens_price_and_nib_talk_quotes_it():
    base = healing_potion_price_gp({})
    flags = {
        "green_hand_campaign_complete": True,
        "green_hand_lasting_quiet_favor": True,
        "bell_quest_complete": True,
    }
    quiet_price = healing_potion_price_gp(flags)
    assert quiet_price == max(0, base - GREEN_HAND_QUIET_DISCOUNT_GP)
    joined = " ".join(_nib_chapter_coda_lines(flags)).casefold()
    assert "quiet hand" in joined or "quieter" in joined or str(quiet_price) in joined

    game = GameEngine(random.Random(9))
    hero = game.create_character(1, "Quiet", "human", "rogue")
    hero.location = "The Goblin Market"
    hero.quest_flags = dict(flags)
    talk, _ = game.resolve_action(hero, "talk to Nib", None)
    nib = " ".join(talk.events).casefold()
    assert str(quiet_price) in nib or "quiet hand" in nib


def test_lasting_steel_heat_raises_price_and_nib_talk_quotes_it():
    base = healing_potion_price_gp({})
    flags = {
        "green_hand_campaign_complete": True,
        "green_hand_lasting_steel_heat": True,
        "bell_quest_complete": True,
    }
    steel_price = healing_potion_price_gp(flags)
    assert steel_price == base + 5
    joined = " ".join(_nib_chapter_coda_lines(flags)).casefold()
    assert "steel" in joined or str(steel_price) in joined

    game = GameEngine(random.Random(11))
    hero = game.create_character(1, "Steel", "human", "fighter")
    hero.location = "The Goblin Market"
    hero.quest_flags = dict(flags)
    talk, _ = game.resolve_action(hero, "talk to Nib", None)
    nib = " ".join(talk.events).casefold()
    assert str(steel_price) in nib or "steel" in nib
    assert steel_price > HEALING_POTION_PRICE_GP


def test_adventure_complete_records_campaign_fact_and_nib_coda():
    game = GameEngine(random.Random(3))
    hero = game.create_character(1, "Echo", "human", "fighter")
    hero.quest_flags[FLAG_ADVENTURE_COMPLETE] = True
    hero.quest_flags[FLAG_VEX_PERSUADED] = True
    record_fact_for_quest_flag(hero, FLAG_ADVENTURE_COMPLETE)
    record_fact_for_quest_flag(hero, FLAG_VEX_PERSUADED)
    ids = {row.get("fact_id") for row in (hero.campaign_facts or [])}
    assert "story:hero:green_hand_adventure_complete" in ids
    assert "story:hero:green_hand_vex_persuaded" in ids
    joined = " ".join(_nib_chapter_coda_lines(hero.quest_flags)).casefold()
    assert "brass" in joined or "quiet" in joined or "potion" in joined
