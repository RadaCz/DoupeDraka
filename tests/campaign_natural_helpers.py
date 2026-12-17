"""Natural campaign spine helpers — playable actions only, no flag inject."""

from __future__ import annotations

import random

from app.director.scene_package import build_scene_package
from app.engine.models import RollResult
from app.engine.service import GameEngine
from tests.combat_turn_helpers import (
    monster_from_hero,
    resolve_pending_ability_choice_for_test,
    sync_combatant,
)


def play_chip(game: GameEngine, hero, interaction_id: str):
    package = build_scene_package(hero)
    row = next(
        (ix for ix in package["interactions"] if ix["interaction_id"] == interaction_id),
        None,
    )
    assert row is not None, f"missing chip {interaction_id} at {hero.location}"
    return game.resolve_action(hero, row["suggested_action_text"], monster_from_hero(hero))


def act(game: GameEngine, hero, action: str):
    result, monster = game.resolve_action(hero, action, monster_from_hero(hero))
    sync_combatant(hero, monster)
    if hero.pending_ability_score_improvement:
        resolve_pending_ability_choice_for_test(game, hero)
    return result


def run_green_hand_quiet_spine_from_shrine(game: GameEngine, hero):
    """Play pay-toll Green Hand through Underground River (no Ch1 flag seeding)."""
    act(game, hero, "ask Caldus about the green hand tolls")
    assert hero.quest_flags.get("green_hand_quest_accepted")

    act(game, hero, "travel to The Goblin Market")
    play_chip(game, hero, "market.travel_moonbroken_landing")
    play_chip(game, hero, "landing.pay_toll")
    act(game, hero, "travel to The Goblin Market")
    play_chip(game, hero, "market.green_hand_courier")
    play_chip(game, hero, "market.travel_soft_ledger_cut")
    play_chip(game, hero, "soft_ledger.read")
    play_chip(game, hero, "soft_ledger.travel_brass_yard")
    play_chip(game, hero, "brass_yard.buy_hush")
    assert hero.quest_flags.get("broken_moon_wharf_known")

    act(game, hero, "travel to The Goblin Market")
    play_chip(game, hero, "market.travel_broken_moon_wharf")
    act(game, hero, "pay Sera crate hush gold")
    assert hero.quest_flags.get("green_hand_camp_fallout_known")

    act(game, hero, "travel to The Goblin Market")
    play_chip(game, hero, "market.travel_bandit_camp_fallout")
    act(game, hero, "pay camp heat gold")
    assert hero.quest_flags.get("river_brass_scavenge_known")

    act(game, hero, "travel to The Goblin Market")
    play_chip(game, hero, "market.travel_shrine_for_river")
    play_chip(game, hero, "shrine.travel_underground_river")
    play_chip(game, hero, "corridor.travel_underground_river")


def finish_river_scavengers_natural(game: GameEngine, hero):
    """Close river beat with bargain when coin is short, pay when affordable."""
    from app.engine.river_brass_scavenge import river_payoff_gp

    assert hero.location == "The Underground River"
    if hero.quest_flags.get("river_brass_scavenge_complete"):
        return
    cost = river_payoff_gp(dict(hero.quest_flags))
    if int(hero.gold or 0) >= cost:
        act(game, hero, "pay the scavengers off")
    else:
        game.skill_check = lambda character, skill, dc: (
            RollResult("1d20", (20,), 2, 22),
            True,
            "",
        )
        play_chip(game, hero, "river.bargain_scavengers")
    assert hero.quest_flags.get("river_brass_scavenge_complete")
    assert hero.quest_flags.get("green_hand_coda_ready")


def run_green_hand_coda_and_echo_offer(game: GameEngine, hero):
    act(game, hero, "travel to The Sunken Corridor")
    act(game, hero, "travel to The Shrine of the Forgotten")
    play_chip(game, hero, "shrine.close_green_hand_war")
    assert hero.quest_flags.get("green_hand_campaign_complete")
    assert hero.quest_flags.get("echo_ward_quest_offered")
    play_chip(game, hero, "shrine.ask_echo_ward")
    assert hero.quest_flags.get("echo_ward_quest_accepted")


def travel_to_echo_crypt(game: GameEngine, hero):
    play_chip(game, hero, "shrine.travel_echo_ward_corridor")
    play_chip(game, hero, "corridor.travel_river_for_echo_ward")
    act(game, hero, "travel to The Forgotten Crypt")
    assert hero.location == "The Forgotten Crypt"


def return_from_echo_crypt_to_shrine(game: GameEngine, hero):
    act(game, hero, "travel to The Underground River")
    act(game, hero, "travel to The Sunken Corridor")
    act(game, hero, "travel to The Shrine of the Forgotten")
    assert hero.location == "The Shrine of the Forgotten"


def pin_echo_skill_success(game: GameEngine):
    game.skill_check = lambda character, skill, dc: (RollResult("1d20", (20,), 2, 22), True, "")


def resolve_echo_study_disarm(game: GameEngine, hero):
    pin_echo_skill_success(game)
    play_chip(game, hero, "crypt.study_echo_ward")
    assert hero.quest_flags.get("echo_ward_studied")
    play_chip(game, hero, "crypt.disarm_echo_glyph")
    assert hero.quest_flags.get("echo_ward_trap_disarmed")


def resolve_echo_bind(game: GameEngine, hero):
    resolve_echo_study_disarm(game, hero)
    play_chip(game, hero, "crypt.bind_echo_ward")


def resolve_echo_silence(game: GameEngine, hero):
    resolve_echo_study_disarm(game, hero)
    play_chip(game, hero, "crypt.silence_echo_ward")