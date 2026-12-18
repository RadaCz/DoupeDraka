"""Natural engine campaign: Ch1 coda → Green Hand → Echo Ward without teleports or flag inject.

Uses playable travel/actions and scene-package chips for graph hops the market cannot shortcut.
Engine proof only — not Mini App E2E.
"""

from __future__ import annotations

import random

from app.director.scene_package import build_scene_package
from app.engine.echo_ward import (
    FLAG_COMPLETE,
    FLAG_FOUGHT,
    FLAG_SILENCED,
    ITEM_MUTED_DUST,
    ITEM_WARNING_CHARM,
)
from app.engine.models import RollResult
from app.engine.quests import main_quest_step_id
from app.engine.service import GameEngine
from app.engine.npc_interactions import _caldus_echo_ward_line
from tests.campaign_natural_helpers import (
    act,
    finish_river_scavengers_natural,
    resolve_echo_bind,
    resolve_echo_fight,
    resolve_echo_silence,
    return_from_echo_crypt_to_shrine,
    run_echo_bind_residue_payoff_to_river,
    run_echo_muted_brass_economy_beat,
    run_green_hand_coda_and_echo_offer,
    run_green_hand_quiet_spine_from_shrine,
    travel_to_echo_crypt,
)
from tests.chapter_one_natural_helpers import run_natural_chapter_closure
def test_natural_quiet_pay_path_to_echo_ward_bind():
    game = GameEngine(random.Random(2))
    hero = game.create_character(1, "Pilgrim", "human", "rogue")
    hero.level = 3
    hero.gold = 80
    hero.inventory.append("Thieves' tools")
    hero.location = "The Shrine of the Forgotten"
    hero.quest_flags = {
        "chapter_one_complete": True,
        "caldus_warden_victory_reported": True,
        "vault_unlocked": True,
        "bell_quest_complete": True,
        "mc_helped_bandit": True,
    }

    run_green_hand_quiet_spine_from_shrine(game, hero)
    act(game, hero, "pay the scavengers off")
    assert hero.quest_flags.get("green_hand_coda_ready")

    run_green_hand_coda_and_echo_offer(game, hero)
    travel_to_echo_crypt(game, hero)

    game.skill_check = lambda character, skill, dc: (RollResult("1d20", (20,), 2, 22), True, "")
    resolve_echo_bind(game, hero)
    assert hero.quest_flags.get(FLAG_COMPLETE)
    assert ITEM_WARNING_CHARM in hero.inventory
    assert main_quest_step_id(hero.quest_flags) is None
    assert "echo_ward_complete" in hero.quest_flags

    return_from_echo_crypt_to_shrine(game, hero)
    line = _caldus_echo_ward_line(hero, hero.quest_flags)
    result = act(game, hero, "talk to Caldus")
    joined = " ".join([line, *result.events]).casefold()
    assert "bound" in joined and ("warning" in joined or "hum" in joined or "charm" in joined)

    run_echo_bind_residue_payoff_to_river(game, hero)


def test_natural_chapter_one_bridge_to_echo_silence_and_caldus():
    """Ch1 natural closure (rogue seed 2) → Green Hand → Echo silence without quest flag seeding."""
    game, hero = run_natural_chapter_closure("rogue", 2)
    assert hero.quest_flags.get("chapter_one_complete")
    assert not hero.quest_flags.get("green_hand_quest_accepted")
    assert hero.location == "The Shrine of the Forgotten"

    run_green_hand_quiet_spine_from_shrine(game, hero)
    finish_river_scavengers_natural(game, hero)
    run_green_hand_coda_and_echo_offer(game, hero)
    travel_to_echo_crypt(game, hero)

    resolve_echo_silence(game, hero)
    assert hero.quest_flags.get(FLAG_SILENCED)
    assert hero.quest_flags.get(FLAG_COMPLETE)
    assert ITEM_MUTED_DUST in hero.inventory
    assert main_quest_step_id(hero.quest_flags) is None

    return_from_echo_crypt_to_shrine(game, hero)
    line = _caldus_echo_ward_line(hero, hero.quest_flags)
    result = act(game, hero, "talk to Caldus")
    joined = " ".join([line, *result.events]).casefold()
    assert "went dark" in joined or "emptier" in joined or "missing warning" in joined

    pkg = build_scene_package(hero)
    recall_ids = {row["fact_id"] for row in pkg["campaign_recall"]}
    assert "story:hero:echo_ward_silenced" in recall_ids
    run_echo_muted_brass_economy_beat(game, hero)


def test_natural_chapter_one_bridge_to_echo_fight_and_caldus():
    """Ch1 natural closure (fighter seed 2) → Green Hand → Echo steel without quest flag seeding."""
    game, hero = run_natural_chapter_closure("fighter", 2)
    assert hero.quest_flags.get("chapter_one_complete")
    assert not hero.quest_flags.get("green_hand_quest_accepted")
    assert hero.location == "The Shrine of the Forgotten"

    run_green_hand_quiet_spine_from_shrine(game, hero)
    finish_river_scavengers_natural(game, hero)
    run_green_hand_coda_and_echo_offer(game, hero)
    travel_to_echo_crypt(game, hero)

    resolve_echo_fight(game, hero)
    assert hero.quest_flags.get(FLAG_FOUGHT)
    assert hero.quest_flags.get(FLAG_COMPLETE)
    assert ITEM_MUTED_DUST in hero.inventory
    assert main_quest_step_id(hero.quest_flags) is None

    return_from_echo_crypt_to_shrine(game, hero)
    line = _caldus_echo_ward_line(hero, hero.quest_flags)
    result = act(game, hero, "talk to Caldus")
    joined = " ".join([line, *result.events]).casefold()
    assert "steel" in joined or "gouge" in joined or "warning pilgrims" in joined

    pkg = build_scene_package(hero)
    recall_ids = {row["fact_id"] for row in pkg["campaign_recall"]}
    assert "story:hero:echo_ward_fought" in recall_ids
    run_echo_muted_brass_economy_beat(game, hero)


def test_natural_chapter_one_cleric_bridge_to_echo_fight_and_caldus():
    """Ch1 natural closure (cleric seed 2) → Green Hand → Echo steel without quest flag seeding."""
    game, hero = run_natural_chapter_closure("cleric", 2)
    assert hero.quest_flags.get("chapter_one_complete")
    assert not hero.quest_flags.get("green_hand_quest_accepted")
    assert hero.location == "The Shrine of the Forgotten"

    run_green_hand_quiet_spine_from_shrine(game, hero)
    finish_river_scavengers_natural(game, hero)
    run_green_hand_coda_and_echo_offer(game, hero)
    travel_to_echo_crypt(game, hero)

    resolve_echo_fight(game, hero)
    assert hero.quest_flags.get(FLAG_FOUGHT)
    assert hero.quest_flags.get(FLAG_COMPLETE)
    assert ITEM_MUTED_DUST in hero.inventory
    assert main_quest_step_id(hero.quest_flags) is None

    return_from_echo_crypt_to_shrine(game, hero)
    line = _caldus_echo_ward_line(hero, hero.quest_flags)
    result = act(game, hero, "talk to Caldus")
    joined = " ".join([line, *result.events]).casefold()
    assert "steel" in joined or "gouge" in joined or "warning pilgrims" in joined

    pkg = build_scene_package(hero)
    recall_ids = {row["fact_id"] for row in pkg["campaign_recall"]}
    assert "story:hero:echo_ward_fought" in recall_ids
    run_echo_muted_brass_economy_beat(game, hero)


def test_natural_chapter_one_wizard_bridge_to_echo_fight_and_caldus():
    """Ch1 natural closure (wizard seed 2) → Green Hand → Echo steel without quest flag seeding."""
    game, hero = run_natural_chapter_closure("wizard", 2)
    assert hero.quest_flags.get("chapter_one_complete")
    assert not hero.quest_flags.get("green_hand_quest_accepted")
    assert hero.location == "The Shrine of the Forgotten"

    run_green_hand_quiet_spine_from_shrine(game, hero)
    finish_river_scavengers_natural(game, hero)
    run_green_hand_coda_and_echo_offer(game, hero)
    travel_to_echo_crypt(game, hero)

    resolve_echo_fight(game, hero)
    assert hero.quest_flags.get(FLAG_FOUGHT)
    assert hero.quest_flags.get(FLAG_COMPLETE)
    assert ITEM_MUTED_DUST in hero.inventory
    assert main_quest_step_id(hero.quest_flags) is None

    return_from_echo_crypt_to_shrine(game, hero)
    line = _caldus_echo_ward_line(hero, hero.quest_flags)
    result = act(game, hero, "talk to Caldus")
    joined = " ".join([line, *result.events]).casefold()
    assert "steel" in joined or "gouge" in joined or "warning pilgrims" in joined

    pkg = build_scene_package(hero)
    recall_ids = {row["fact_id"] for row in pkg["campaign_recall"]}
    assert "story:hero:echo_ward_fought" in recall_ids
    run_echo_muted_brass_economy_beat(game, hero)

