"""River ledger close + pilgrim watch after silt-heart — forward campaign pull."""

from app.engine.service import GameEngine
from app.engine.quests import chapter_one_objective_overlay
from app.engine.waterway_silt_coda import (
    FLAG_LEDGER_CLOSED,
    FLAG_PILGRIM_WATCH_COMPLETE,
    try_close_waterway_ledger_at_caldus,
    try_pilgrim_watch_patrol,
)


def _post_silt_hero(**extra):
    game = GameEngine()
    hero = game.create_character(1, "Vela", "halfling", "rogue")
    hero.quest_flags.update(
        {
            "green_hand_campaign_complete": True,
            "echo_ward_complete": True,
            "silt_heart_echo_settled": True,
            "silt_heart_echo_quiet": True,
        }
    )
    hero.quest_flags.update(extra)
    return game, hero


def test_caldus_closes_river_ledger_after_silt():
    game, hero = _post_silt_hero()
    hero.location = "The Shrine of the Forgotten"
    result, _ = try_close_waterway_ledger_at_caldus(
        game, hero, "talk to Caldus about the silt-heart stilled"
    )
    assert result is not None
    assert hero.quest_flags.get(FLAG_LEDGER_CLOSED)
    assert hero.quest_flags.get("waterway_pilgrim_watch_named")
    assert "You gain 60 XP" in " ".join(result.events)


def test_pilgrim_watch_after_ledger_close():
    game, hero = _post_silt_hero(waterway_river_ledger_closed=True, waterway_pilgrim_watch_named=True)
    hero.location = "The Sunken Corridor"
    hero.abilities = dict(hero.abilities or {})
    hero.abilities["wisdom"] = 18
    result = try_pilgrim_watch_patrol(game, hero, "walk the pilgrim watch in the corridor")
    assert result is not None
    assert hero.quest_flags.get(FLAG_PILGRIM_WATCH_COMPLETE)
    assert any("Survival check" in line for line in result.events)


def test_green_hand_router_returns_pilgrim_watch_tuple():
    from app.engine.green_hand_arc import try_green_hand_arc

    game, hero = _post_silt_hero(
        waterway_river_ledger_closed=True,
        waterway_pilgrim_watch_named=True,
    )
    hero.location = "The Sunken Corridor"
    routed = try_green_hand_arc(game, hero, "walk the pilgrim watch in the corridor", None)
    assert routed is not None
    result, monster = routed
    assert result is not None
    assert hero.quest_flags.get(FLAG_PILGRIM_WATCH_COMPLETE)


def test_objective_chain_after_silt_settle():
    _game, hero = _post_silt_hero()
    overlay = chapter_one_objective_overlay(hero)
    assert overlay["objective_label"] == "Tell Caldus the silt-heart stilled"

    hero.quest_flags["waterway_river_ledger_closed"] = True
    hero.quest_flags["waterway_pilgrim_watch_named"] = True
    overlay = chapter_one_objective_overlay(hero)
    assert overlay["objective_label"] == "Walk the pilgrim watch"

    hero.quest_flags["waterway_pilgrim_watch_complete"] = True
    overlay = chapter_one_objective_overlay(hero)
    assert overlay["objective_label"] == "Hear the market fence line"