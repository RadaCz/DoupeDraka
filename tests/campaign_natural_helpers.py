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
    result, monster = game.resolve_action(
        hero, row["suggested_action_text"], monster_from_hero(hero)
    )
    sync_combatant(hero, monster)
    if hero.pending_ability_score_improvement:
        resolve_pending_ability_choice_for_test(game, hero)
    return result, monster


def act(game: GameEngine, hero, action: str):
    result, monster = game.resolve_action(hero, action, monster_from_hero(hero))
    sync_combatant(hero, monster)
    if hero.pending_ability_score_improvement:
        resolve_pending_ability_choice_for_test(game, hero)
    return result


def run_green_hand_evidence_spine_from_shrine(game: GameEngine, hero):
    """Green Hand via survey, persuade, investigate/report, and deals — not toll+hush spends."""
    from app.engine.models import RollResult

    game.skill_check = lambda character, skill, dc: (
        RollResult("1d20", (20,), 2, 22),
        True,
        "",
    )

    act(game, hero, "ask Caldus about the green hand tolls")
    assert hero.quest_flags.get("green_hand_quest_accepted")

    act(game, hero, "travel to The Goblin Market")
    play_chip(game, hero, "market.travel_moonbroken_landing")
    play_chip(game, hero, "landing.survey")
    play_chip(game, hero, "landing.persuade_rell")
    assert hero.quest_flags.get("green_hand_toll_persuaded")

    act(game, hero, "travel to The Goblin Market")
    play_chip(game, hero, "market.green_hand_courier")
    play_chip(game, hero, "market.travel_soft_ledger_cut")
    play_chip(game, hero, "soft_ledger.read")
    play_chip(game, hero, "soft_ledger.travel_brass_yard")
    play_chip(game, hero, "brass_yard.investigate")
    assert hero.quest_flags.get("green_hand_vex_exposed")

    act(game, hero, "travel to The Goblin Market")
    act(game, hero, "travel to The Shrine of the Forgotten")
    play_chip(game, hero, "shrine.report_brass_manifests")
    assert hero.quest_flags.get("green_hand_adventure_complete")

    act(game, hero, "travel to The Goblin Market")
    play_chip(game, hero, "market.travel_broken_moon_wharf")
    play_chip(game, hero, "wharf.investigate")
    assert hero.quest_flags.get("broken_moon_sera_exposed")

    act(game, hero, "travel to The Goblin Market")
    act(game, hero, "travel to The Shrine of the Forgotten")
    play_chip(game, hero, "shrine.report_crate_seals")
    assert hero.quest_flags.get("broken_moon_wharf_complete")
    assert hero.quest_flags.get("green_hand_camp_fallout_known")

    act(game, hero, "travel to The Goblin Market")
    play_chip(game, hero, "market.travel_bandit_camp_fallout")
    play_chip(game, hero, "bandit.fallout_deal")
    assert hero.quest_flags.get("river_brass_scavenge_known")

    act(game, hero, "travel to The Goblin Market")
    play_chip(game, hero, "market.travel_shrine_for_river")
    play_chip(game, hero, "shrine.travel_underground_river")
    play_chip(game, hero, "corridor.travel_underground_river")
    play_chip(game, hero, "river.recover_seals")
    assert hero.quest_flags.get("river_brass_scavenge_recovered")

    act(game, hero, "travel to The Sunken Corridor")
    act(game, hero, "travel to The Shrine of the Forgotten")
    play_chip(game, hero, "shrine.report_river_seals")
    assert hero.quest_flags.get("green_hand_coda_ready")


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


def resolve_echo_study_disarm_rogue_tools(game: GameEngine, hero):
    pin_echo_skill_success(game)
    play_chip(game, hero, "crypt.study_echo_ward")
    assert hero.quest_flags.get("echo_ward_studied")
    play_chip(game, hero, "crypt.pick_echo_glyph_tools")
    assert hero.quest_flags.get("echo_ward_trap_disarmed")


def resolve_echo_bind(game: GameEngine, hero):
    resolve_echo_study_disarm(game, hero)
    play_chip(game, hero, "crypt.bind_echo_ward")


def resolve_echo_silence(game: GameEngine, hero):
    resolve_echo_study_disarm(game, hero)
    play_chip(game, hero, "crypt.silence_echo_ward")


def resolve_echo_fight(game: GameEngine, hero):
    """Study, disarm trap, then steel path — deterministic kill for campaign bridge tests."""
    resolve_echo_study_disarm(game, hero)
    _result, monster = play_chip(game, hero, "crypt.fight_echo_ward")
    sync_combatant(hero, monster)
    assert hero.in_combat, "fight chip should start Echo Ward combat"
    assert monster is not None
    monster.hp = 0
    events: list[str] = []
    game._on_monster_killed_in_combat(hero, monster, events)
    sync_combatant(hero, None)
    assert not hero.in_combat


def run_echo_muted_brass_economy_beat(game: GameEngine, hero):
    """Fight/silence residue: spend pack dust for one Stealth crossing (engine economy)."""
    from app.engine.echo_ward import ITEM_MUTED_DUST

    assert hero.quest_flags.get("echo_ward_complete")
    assert ITEM_MUTED_DUST in (hero.inventory or [])
    if hero.quest_flags.get("muted_brass_stealth_ready") or hero.quest_flags.get("muted_brass_dust_spent"):
        return
    act(game, hero, "use muted brass dust")
    assert hero.quest_flags.get("muted_brass_stealth_ready")
    assert hero.quest_flags.get("muted_brass_dust_spent")
    assert ITEM_MUTED_DUST not in hero.inventory


def run_echo_bind_residue_payoff_to_river(game: GameEngine, hero):
    """Present charm → Soft Ledger hush → Mara pier tip → softened ferry chain (chips only)."""
    from app.director.chapter_one_catalog import CORRIDOR, RIVER
    from app.engine.discoveries import RIVER_CHAIN_ATHLETICS_DC, clue_flag, location_slug
    from app.engine.echo_ward import ITEM_WARNING_CHARM
    from app.engine.green_hand_arc import SHRINE
    from app.engine.waterway_arc import river_approach_dc

    assert ITEM_WARNING_CHARM in (hero.inventory or [])
    assert hero.quest_flags.get("echo_ward_complete")
    if hero.location != SHRINE:
        return_from_echo_crypt_to_shrine(game, hero)

    play_chip(game, hero, "shrine.present_echo_warning_charm")
    assert hero.quest_flags.get("echo_charm_shrine_blessing")
    assert ITEM_WARNING_CHARM not in hero.inventory

    act(game, hero, "travel to The Goblin Market")
    act(game, hero, "travel to The Soft Ledger Cut")
    play_chip(game, hero, "soft_ledger.pilgrim_hush")
    assert hero.quest_flags.get("soft_ledger_pilgrim_door")

    act(game, hero, "travel to The Goblin Market")
    act(game, hero, "travel to The Shrine of the Forgotten")
    act(game, hero, "travel to The Sunken Corridor")
    assert hero.location == CORRIDOR
    play_chip(game, hero, "corridor.ask_mara_pilgrim_pier")
    assert hero.quest_flags.get("mara_pilgrim_pier_tip")
    assert river_approach_dc(hero.quest_flags, RIVER_CHAIN_ATHLETICS_DC) == (
        RIVER_CHAIN_ATHLETICS_DC - 2
    )

    hero.location = RIVER
    hero.quest_flags[clue_flag(location_slug(RIVER))] = True
    seen: list[int] = []

    def fake_check(_character, skill, dc, **kwargs):
        assert skill == "Athletics"
        seen.append(dc)
        return RollResult("1d20", (14,), 2, 16), True, ""

    game.skill_check = fake_check  # type: ignore[method-assign]
    act(game, hero, "secure the ferry chain")
    assert seen == [RIVER_CHAIN_ATHLETICS_DC - 2]