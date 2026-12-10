"""Unspent altar aftermath must change mid-chapter Shrine/Corridor options + Mara talk."""

from __future__ import annotations

from app.campaign_facts import recall_lines_for_context, record_fact_for_quest_flag
from app.director.scene_package import build_scene_package
from app.engine.service import GameEngine

CORRIDOR = "The Sunken Corridor"
SHRINE = "The Shrine of the Forgotten"
MARKET = "The Goblin Market"


def _hero(loc: str, **flags):
    game = GameEngine()
    hero = game.create_character(940_001, "AltarCorridor", "human", "fighter")
    hero.level = 2
    hero.location = loc
    hero.quest_flags["bell_quest_accepted"] = True
    hero.quest_flags["mara_warned"] = True
    hero.quest_flags["heard_waterway_danger"] = True
    hero.quest_flags["mc_altar_seen"] = True
    hero.quest_flags.update(flags)
    return game, hero


def _ids(pkg) -> set[str]:
    return {s["interaction_id"] for s in pkg["ui_suggestions"]}


def test_respect_unlocks_shrine_and_corridor_favor_travel_chips():
    game, hero = _hero(CORRIDOR, mc_respected_altar=True)
    record_fact_for_quest_flag(hero, "mc_respected_altar")

    pkg = build_scene_package(hero)
    assert "corridor.return_for_pilgrim_favor" in _ids(pkg)
    assert "corridor.return_to_wash_coins" not in _ids(pkg)
    assert "travel.to_shrine_of_the_forgotten" not in _ids(pkg)
    facts = " ".join(pkg["description_facts"]).casefold()
    assert "pilgrim" in facts or "charity" in facts or "nib" in facts

    recall = " ".join(
        recall_lines_for_context(hero, location=CORRIDOR, npc_id="mara")
    ).casefold()
    assert "altar" in recall or "offering" in recall or "respect" in recall

    before = dict(hero.quest_flags)
    talk, _ = game.resolve_action(hero, "talk to Mara", None)
    text = " ".join(talk.events).casefold()
    assert "pilgrim" in text or "charity" in text or "nib" in text
    assert hero.quest_flags == before

    travel, _ = game.resolve_action(hero, "travel to The Shrine of the Forgotten", None)
    assert travel.state_changed
    assert hero.location == SHRINE

    shrine_pkg = build_scene_package(hero)
    assert "shrine.collect_pilgrim_favor" in _ids(shrine_pkg)
    assert "travel.to_goblin_market" not in _ids(shrine_pkg)

    market_travel, _ = game.resolve_action(hero, "travel to The Goblin Market", None)
    assert market_travel.state_changed
    assert hero.location == MARKET


def test_took_gold_unlocks_wash_travel_chips_instead():
    game, hero = _hero(CORRIDOR, mc_took_altar_gold=True)
    record_fact_for_quest_flag(hero, "mc_took_altar_gold")

    pkg = build_scene_package(hero)
    assert "corridor.return_to_wash_coins" in _ids(pkg)
    assert "corridor.return_for_pilgrim_favor" not in _ids(pkg)

    talk, _ = game.resolve_action(hero, "talk to Mara", None)
    text = " ".join(talk.events).casefold()
    assert "wash" in text or "pilgrim" in text or "coin" in text or "nib" in text

    travel, _ = game.resolve_action(hero, "travel to The Shrine of the Forgotten", None)
    assert hero.location == SHRINE
    assert "shrine.wash_pilgrim_heat" in _ids(build_scene_package(hero))
    assert "shrine.collect_pilgrim_favor" not in _ids(build_scene_package(hero))


def test_claimed_favor_hides_corridor_and_shrine_favor_chips():
    _, hero = _hero(
        CORRIDOR,
        mc_respected_altar=True,
        mc_altar_favor_claimed=True,
    )
    pkg = build_scene_package(hero)
    assert "corridor.return_for_pilgrim_favor" not in _ids(pkg)

    hero.location = SHRINE
    assert "shrine.collect_pilgrim_favor" not in _ids(build_scene_package(hero))
    assert "travel.to_goblin_market" in _ids(build_scene_package(hero))


def test_washed_coins_hide_wash_travel_chips():
    _, hero = _hero(
        CORRIDOR,
        mc_took_altar_gold=True,
        mc_altar_coins_washed=True,
    )
    assert "corridor.return_to_wash_coins" not in _ids(build_scene_package(hero))
    hero.location = SHRINE
    assert "shrine.wash_pilgrim_heat" not in _ids(build_scene_package(hero))


def test_favor_corridor_option_survives_reload_shape():
    game, hero = _hero(CORRIDOR, mc_respected_altar=True)
    record_fact_for_quest_flag(hero, "mc_respected_altar")
    game2 = GameEngine()
    hero2 = game2.create_character(940_002, "AltarReload", "human", "fighter")
    hero2.location = CORRIDOR
    hero2.quest_flags = dict(hero.quest_flags)
    record_fact_for_quest_flag(hero2, "mc_respected_altar")
    pkg = build_scene_package(hero2)
    assert "corridor.return_for_pilgrim_favor" in _ids(pkg)
    talk, _ = game2.resolve_action(hero2, "talk to Mara", None)
    joined = " ".join(talk.events).casefold()
    assert "pilgrim" in joined or "charity" in joined or "nib" in joined
