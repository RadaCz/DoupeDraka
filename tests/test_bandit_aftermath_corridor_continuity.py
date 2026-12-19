"""Unspent bandit mercy/refuse aftermath must change mid-chapter Shrine/Corridor options."""

from __future__ import annotations

from app.campaign_facts import record_fact_for_quest_flag
from app.director.scene_package import build_scene_package
from app.engine.service import GameEngine

CORRIDOR = "The Sunken Corridor"
SHRINE = "The Shrine of the Forgotten"
MARKET = "The Goblin Market"


def _hero(loc: str, **flags):
    game = GameEngine()
    hero = game.create_character(950_001, "BanditCorridor", "human", "fighter")
    hero.level = 2
    hero.location = loc
    hero.quest_flags["bell_quest_accepted"] = True
    hero.quest_flags["mara_warned"] = True
    hero.quest_flags["heard_waterway_danger"] = True
    hero.quest_flags["bandit_shrine_evidence"] = True
    hero.quest_flags.update(flags)
    return game, hero


def _ids(pkg) -> set[str]:
    return {s["interaction_id"] for s in pkg["ui_suggestions"]}


def test_helped_bandit_unlocks_runner_cache_travel_chips():
    game, hero = _hero(CORRIDOR, mc_helped_bandit=True, mc_wounded_bandit_seen=True)
    record_fact_for_quest_flag(hero, "mc_helped_bandit")

    pkg = build_scene_package(hero)
    assert "corridor.return_for_runner_cache" in _ids(pkg)
    assert "corridor.return_for_pilgrim_favor" not in _ids(pkg)
    facts = " ".join(pkg["description_facts"]).casefold()
    assert "fence" in facts or "nib" in facts or "runner" in facts

    before = dict(hero.quest_flags)
    talk, _ = game.resolve_action(hero, "talk to Mara", None)
    text = " ".join(talk.events).casefold()
    assert "fence" in text or "nib" in text or "runner" in text
    assert hero.quest_flags == before

    travel, _ = game.resolve_action(hero, "travel to The Shrine of the Forgotten", None)
    assert travel.state_changed
    assert hero.location == SHRINE
    assert "shrine.collect_runner_cache" in _ids(build_scene_package(hero))
    assert "travel.to_goblin_market" not in _ids(build_scene_package(hero))

    market_travel, _ = game.resolve_action(hero, "travel to The Goblin Market", None)
    assert market_travel.state_changed
    assert hero.location == MARKET
    assert "market.search_runner_cache" in _ids(build_scene_package(hero))


def test_packing_slip_unpressed_changes_travel_chips():
    _, hero = _hero(
        CORRIDOR,
        mc_helped_bandit=True,
        mc_wounded_bandit_seen=True,
        mc_bandit_runner_cache_found=True,
    )
    assert "corridor.return_to_press_slip" in _ids(build_scene_package(hero))
    assert "corridor.return_for_runner_cache" not in _ids(build_scene_package(hero))
    hero.location = SHRINE
    assert "shrine.press_runner_slip_at_market" in _ids(build_scene_package(hero))


def test_refuse_iou_unspent_changes_travel_chips():
    game, hero = _hero(
        CORRIDOR,
        mc_refused_bandit=True,
        mc_wounded_bandit_seen=True,
        mc_bandit_refuse_scrap_taken=True,
    )
    record_fact_for_quest_flag(hero, "mc_refused_bandit")
    assert "corridor.return_to_press_iou" in _ids(build_scene_package(hero))

    talk, _ = game.resolve_action(hero, "talk to Mara", None)
    text = " ".join(talk.events).casefold()
    assert "iou" in text or "nib" in text or "hush" in text

    hero.location = SHRINE
    assert "shrine.press_refuse_iou_at_market" in _ids(build_scene_package(hero))
    market_travel, _ = game.resolve_action(hero, "travel to The Goblin Market", None)
    assert hero.location == MARKET
    assert "market.press_refuse_iou" in _ids(build_scene_package(hero))


def test_altar_favor_outranks_runner_cache_on_same_travel_exit():
    _, hero = _hero(
        CORRIDOR,
        mc_respected_altar=True,
        mc_altar_seen=True,
        mc_helped_bandit=True,
        mc_wounded_bandit_seen=True,
    )
    ids = _ids(build_scene_package(hero))
    assert "corridor.return_for_pilgrim_favor" in ids
    assert "corridor.return_for_runner_cache" not in ids


def test_spent_slip_hides_press_travel_chips():
    _, hero = _hero(
        CORRIDOR,
        mc_helped_bandit=True,
        mc_bandit_runner_cache_found=True,
        mc_bandit_slip_pressed=True,
    )
    assert "corridor.return_to_press_slip" not in _ids(build_scene_package(hero))
    hero.location = SHRINE
    assert "shrine.press_runner_slip_at_market" not in _ids(build_scene_package(hero))


def test_runner_cache_corridor_survives_reload_shape():
    game, hero = _hero(CORRIDOR, mc_helped_bandit=True, mc_wounded_bandit_seen=True)
    record_fact_for_quest_flag(hero, "mc_helped_bandit")
    game2 = GameEngine()
    hero2 = game2.create_character(950_002, "BanditReload", "human", "fighter")
    hero2.location = CORRIDOR
    hero2.quest_flags = dict(hero.quest_flags)
    record_fact_for_quest_flag(hero2, "mc_helped_bandit")
    assert "corridor.return_for_runner_cache" in _ids(build_scene_package(hero2))
    talk, _ = game2.resolve_action(hero2, "talk to Mara", None)
    joined = " ".join(talk.events).casefold()
    assert "fence" in joined or "nib" in joined or "runner" in joined


def test_bandit_camp_mercy_outranks_ledger_return_on_market_exit():
    game, hero = _hero(
        "The Bandit Camp",
        mc_helped_bandit=True,
        mc_wounded_bandit_seen=True,
        bandit_shrine_evidence=True,
    )
    ids = _ids(build_scene_package(hero))
    assert "bandit.collect_runner_cache_at_market" in ids
    assert "bandit.return_with_ledger" not in ids
    travel, _ = game.resolve_action(hero, "travel to The Goblin Market", None)
    assert travel.state_changed
    assert hero.location == MARKET
    assert "market.search_runner_cache" in _ids(build_scene_package(hero))


def test_bandit_camp_iou_travel_when_scrap_taken():
    _, hero = _hero(
        "The Bandit Camp",
        mc_refused_bandit=True,
        mc_wounded_bandit_seen=True,
        mc_bandit_refuse_scrap_taken=True,
        bandit_shrine_evidence=True,
        vault_unlocked=True,
    )
    hero.level = 2
    pkg = build_scene_package(hero)
    interaction_ids = {ix["interaction_id"] for ix in pkg["interactions"]}
    assert "bandit.press_iou_at_market" in interaction_ids
    assert "bandit.return_with_ledger" not in interaction_ids
    ui_ids = _ids(pkg)
    assert "bandit.press_iou_at_market" in ui_ids
    assert "prep.seek_crypt_relic_via_route" in ui_ids


def test_bandit_camp_ledger_return_when_aftermath_spent():
    _, hero = _hero(
        "The Bandit Camp",
        mc_helped_bandit=True,
        mc_bandit_runner_cache_found=True,
        mc_bandit_slip_pressed=True,
        bandit_shrine_evidence=True,
    )
    ids = _ids(build_scene_package(hero))
    assert "bandit.return_with_ledger" in ids
    assert "bandit.collect_runner_cache_at_market" not in ids
    assert "bandit.press_slip_at_market" not in ids
