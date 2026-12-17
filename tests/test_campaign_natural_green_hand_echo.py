"""Natural engine campaign: Ch1 coda → Green Hand → Echo Ward without teleports or flag inject.

Uses playable travel/actions and scene-package chips for graph hops the market cannot shortcut.
Engine proof only — not Mini App E2E.
"""

from __future__ import annotations

import random

from app.director.scene_package import build_scene_package
from app.engine.echo_ward import FLAG_COMPLETE, ITEM_WARNING_CHARM
from app.engine.models import RollResult
from app.engine.quests import main_quest_step_id
from app.engine.service import GameEngine
from tests.combat_turn_helpers import (
    monster_from_hero,
    resolve_pending_ability_choice_for_test,
    sync_combatant,
)


def _play_chip(game: GameEngine, hero, interaction_id: str):
    package = build_scene_package(hero)
    row = next(
        (ix for ix in package["interactions"] if ix["interaction_id"] == interaction_id),
        None,
    )
    assert row is not None, f"missing chip {interaction_id} at {hero.location}"
    return game.resolve_action(hero, row["suggested_action_text"], monster_from_hero(hero))


def _act(game: GameEngine, hero, action: str):
    result, monster = game.resolve_action(hero, action, monster_from_hero(hero))
    sync_combatant(hero, monster)
    if hero.pending_ability_score_improvement:
        resolve_pending_ability_choice_for_test(game, hero)
    return result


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

    _act(game, hero, "ask Caldus about the green hand tolls")
    assert hero.quest_flags.get("green_hand_quest_accepted")

    _act(game, hero, "travel to The Goblin Market")
    _act(game, hero, "travel to The Moonbroken Landing")
    _play_chip(game, hero, "landing.pay_toll")
    _act(game, hero, "travel to The Goblin Market")
    _play_chip(game, hero, "market.green_hand_courier")
    _play_chip(game, hero, "market.travel_soft_ledger_cut")
    _play_chip(game, hero, "soft_ledger.read")
    _play_chip(game, hero, "soft_ledger.travel_brass_yard")
    _play_chip(game, hero, "brass_yard.buy_hush")
    assert hero.quest_flags.get("broken_moon_wharf_known")

    _act(game, hero, "travel to The Goblin Market")
    _play_chip(game, hero, "market.travel_broken_moon_wharf")
    _act(game, hero, "pay Sera crate hush gold")
    assert hero.quest_flags.get("green_hand_camp_fallout_known")

    _act(game, hero, "travel to The Goblin Market")
    _play_chip(game, hero, "market.travel_bandit_camp_fallout")
    _act(game, hero, "pay camp heat gold")
    assert hero.quest_flags.get("river_brass_scavenge_known")

    _act(game, hero, "travel to The Goblin Market")
    _play_chip(game, hero, "market.travel_shrine_for_river")
    _play_chip(game, hero, "shrine.travel_underground_river")
    _play_chip(game, hero, "corridor.travel_underground_river")
    _act(game, hero, "pay the scavengers off")
    assert hero.quest_flags.get("green_hand_coda_ready")

    _act(game, hero, "travel to The Sunken Corridor")
    _act(game, hero, "travel to The Shrine of the Forgotten")
    _play_chip(game, hero, "shrine.close_green_hand_war")
    assert hero.quest_flags.get("green_hand_campaign_complete")
    assert hero.quest_flags.get("green_hand_lasting_quiet_favor")
    assert hero.quest_flags.get("echo_ward_quest_offered")

    _play_chip(game, hero, "shrine.ask_echo_ward")
    assert hero.quest_flags.get("echo_ward_quest_accepted")

    _play_chip(game, hero, "shrine.travel_echo_ward_corridor")
    _play_chip(game, hero, "corridor.travel_river_for_echo_ward")
    _act(game, hero, "travel to The Forgotten Crypt")

    assert hero.location == "The Forgotten Crypt"
    # Echo Ward skill beats use engine RNG — pin success so this test proves routing, not DC tables.
    game.skill_check = lambda character, skill, dc: (RollResult("1d20", (20,), 2, 22), True, "")
    _play_chip(game, hero, "crypt.study_echo_ward")
    assert hero.quest_flags.get("echo_ward_studied")
    _play_chip(game, hero, "crypt.disarm_echo_glyph")
    _play_chip(game, hero, "crypt.bind_echo_ward")
    assert hero.quest_flags.get(FLAG_COMPLETE)
    assert ITEM_WARNING_CHARM in hero.inventory
    assert main_quest_step_id(hero.quest_flags) is None
    assert "echo_ward_complete" in hero.quest_flags