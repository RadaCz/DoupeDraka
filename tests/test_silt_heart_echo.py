"""Post–Echo silt-heart pulse at the Underground River."""

from __future__ import annotations

import random

from app.director.scene_package import build_scene_package
from app.engine.river_brass_scavenge import FLAG_RIVER_COMPLETE, FLAG_RIVER_KNOWN, RIVER, persuade_river_dc
from app.engine.service import GameEngine
from app.engine.silt_heart_echo import (
    FLAG_ATTUNED,
    FLAG_MEMORY,
    FLAG_QUIET,
    FLAG_SETTLED,
    FLAG_STEEL,
    silt_heart_echo_eligible,
)


def _post_echo_river_hero(game: GameEngine):
    hero = game.create_character(1, "Pulse", "human", "cleric")
    hero.level = 4
    hero.hp = 32
    hero.max_hp = 32
    hero.location = RIVER
    hero.inventory = ["Echo warning charm"]
    hero.quest_flags = {
        "chapter_one_complete": True,
        "green_hand_campaign_complete": True,
        "echo_ward_complete": True,
        "echo_ward_bound": True,
        "waterway_silt_heart_named": True,
        FLAG_RIVER_KNOWN: True,
        FLAG_RIVER_COMPLETE: True,
    }
    return hero


def test_reload_repairs_silt_heart_story_combat_range():
    from app.campaign_facts import hydrate_campaign_facts_on_load
    from app.engine.silt_heart_echo import FLAG_FIGHT_ENGAGED

    game = GameEngine(random.Random(1))
    hero = _post_echo_river_hero(game)
    hero.quest_flags[FLAG_FIGHT_ENGAGED] = True
    hero.in_combat = True
    hero.combatant = {"name": "Kobold", "hp": 5, "max_hp": 5, "armor_class": 12, "attack_bonus": 4, "damage": "1d4+2", "reward_xp": 25, "saving_throws": {}}
    hero.combat_distance_ft = 60
    hydrate_campaign_facts_on_load(hero)
    assert hero.combat_distance_ft == 5


def test_reload_clears_ghost_story_combat_without_combatant():
    from app.campaign_facts import hydrate_campaign_facts_on_load
    from app.engine.waterway_silt_breach import FLAG_BREACH_FIGHT_ENGAGED

    game = GameEngine(random.Random(2))
    hero = _post_echo_river_hero(game)
    hero.quest_flags[FLAG_BREACH_FIGHT_ENGAGED] = True
    hero.in_combat = True
    hero.combatant = None
    hydrate_campaign_facts_on_load(hero)
    assert not hero.in_combat
    assert not hero.quest_flags.get(FLAG_BREACH_FIGHT_ENGAGED)


def test_silt_heart_echo_eligible_after_echo():
    flags = {
        "echo_ward_complete": True,
        "waterway_silt_heart_named": True,
        FLAG_RIVER_KNOWN: True,
        FLAG_RIVER_COMPLETE: True,
    }
    assert silt_heart_echo_eligible(flags)
    flags[FLAG_SETTLED] = True
    assert not silt_heart_echo_eligible(flags)


def test_bound_listen_settles_silt_heart_echo():
    game = GameEngine(random.Random(2))
    hero = _post_echo_river_hero(game)
    game.skill_check = lambda character, skill, dc: (
        type("R", (), {"total": 20, "natural": 18, "modifier": 5})(),
        True,
        "",
    )
    first, monster = game.resolve_action(hero, "listen to the silt-heart pulse", None)
    assert monster is None
    assert first.state_changed
    assert hero.quest_flags.get(FLAG_ATTUNED)
    assert not hero.quest_flags.get(FLAG_SETTLED)
    result, monster = game.resolve_action(hero, "listen to the silt-heart pulse", None)
    assert monster is None
    assert result.state_changed
    assert hero.quest_flags.get(FLAG_SETTLED)
    assert hero.quest_flags.get(FLAG_MEMORY)
    joined = " ".join(result.events).casefold()
    assert "silt-heart" in joined or "memory" in joined or "bound" in joined


def test_silence_path_uses_stealth():
    game = GameEngine(random.Random(4))
    hero = _post_echo_river_hero(game)
    hero.inventory = ["Muted brass dust"]
    hero.quest_flags.pop("echo_ward_bound", None)
    hero.quest_flags["echo_ward_silenced"] = True
    hero.quest_flags["muted_brass_stealth_ready"] = True
    checks: list[str] = []

    def _check(character, skill, dc):
        checks.append(skill)
        return (
            type("R", (), {"total": 18, "natural": 15, "modifier": 3})(),
            True,
            "",
        )

    game.skill_check = _check
    game.resolve_action(hero, "listen to the silt-heart pulse", None)
    result, _ = game.resolve_action(hero, "listen to the silt-heart pulse", None)
    assert result.state_changed
    assert "Stealth" in checks
    assert hero.quest_flags.get(FLAG_QUIET)


def test_scene_package_offers_listen_chip():
    game = GameEngine(random.Random(1))
    hero = _post_echo_river_hero(game)
    pkg = build_scene_package(hero)
    assert pkg is not None
    ids = {ix.get("interaction_id") for ix in (pkg.get("interactions") or [])}
    assert "river.listen_silt_heart_echo" in ids


def test_silt_heart_echo_resolves_via_explore_path():
    """Chip-bound ``explore`` intent must not fall through to generic survey."""
    game = GameEngine(random.Random(7))
    hero = _post_echo_river_hero(game)
    hero.quest_flags.pop("echo_ward_bound", None)
    hero.quest_flags["echo_ward_silenced"] = True
    game.skill_check = lambda character, skill, dc: (
        type("R", (), {"total": 17, "natural": 14, "modifier": 3})(),
        True,
        "",
    )
    game._explore(hero, "listen to the silt-heart pulse")
    result, monster = game._explore(hero, "listen to the silt-heart pulse")
    assert monster is None
    assert result.state_changed
    assert hero.quest_flags.get(FLAG_QUIET)


def test_steel_fight_settles_silt_heart_echo():
    game = GameEngine(random.Random(9))
    hero = _post_echo_river_hero(game)
    hero.quest_flags.pop("echo_ward_bound", None)
    hero.quest_flags["echo_ward_fought"] = True
    result, monster = game._explore(hero, "attack the silt-heart surge")
    assert monster is not None
    assert hero.quest_flags.get(FLAG_ATTUNED)
    assert hero.in_combat
    assert result.state_changed


def test_steel_fight_victory_settles_pulse():
    from app.engine.silt_heart_echo import FLAG_FIGHT_ENGAGED, FLAG_SETTLED, FLAG_STEEL

    game = GameEngine(random.Random(3))
    hero = _post_echo_river_hero(game)
    hero.quest_flags.pop("echo_ward_bound", None)
    hero.quest_flags["echo_ward_fought"] = True
    _, monster = game.resolve_action(hero, "attack the silt-heart surge", None)
    assert monster is not None
    assert hero.quest_flags.get(FLAG_FIGHT_ENGAGED)
    events: list[str] = []
    game._on_monster_killed_in_combat(hero, monster, events)
    assert hero.quest_flags.get(FLAG_SETTLED)
    assert hero.quest_flags.get(FLAG_STEEL)
    assert not hero.quest_flags.get(FLAG_FIGHT_ENGAGED)


def test_steel_fight_chip_uses_silt_handler_on_resolve_action():
    """Mini App fight chip text must not fall through to empty combat attack."""
    game = GameEngine(random.Random(9))
    hero = _post_echo_river_hero(game)
    hero.quest_flags.pop("echo_ward_bound", None)
    hero.quest_flags["echo_ward_fought"] = True
    result, monster = game.resolve_action(hero, "attack the silt-heart surge", None)
    assert monster is not None
    assert hero.in_combat
    assert result.state_changed
    joined = " ".join(result.events).casefold()
    assert "no enemy is in front of you" not in joined


def test_silt_heart_echo_aftermath_at_shrine_and_market():
    from app.campaign_facts import record_fact_for_quest_flag

    game = GameEngine(random.Random(1))
    hero = _post_echo_river_hero(game)
    hero.quest_flags.update(
        {
            FLAG_SETTLED: True,
            FLAG_STEEL: True,
            "river_brass_scavenge_complete": True,
        }
    )
    record_fact_for_quest_flag(hero, FLAG_SETTLED)
    record_fact_for_quest_flag(hero, FLAG_STEEL)
    hero.location = "The Shrine of the Forgotten"
    talk, _ = game.resolve_action(hero, "talk to Caldus", None)
    caldus = " ".join(talk.events).casefold()
    assert "silt" in caldus and "steel" in caldus

    hero.location = "The Goblin Market"
    nib, _ = game.resolve_action(hero, "talk to Nib", None)
    nib_text = " ".join(nib.events).casefold()
    assert "silt" in nib_text


def test_reconcile_backfills_ledger_hush_for_legacy_quiet_settle():
    from app.engine.silt_heart_echo import (
        FLAG_QUIET,
        FLAG_SETTLED,
        FLAG_SOFT_LEDGER_HUSH,
        reconcile_silt_heart_ledger_hush,
    )

    game = GameEngine()
    hero = game.create_character(1, "Hero", "halfling", "rogue")
    hero.quest_flags[FLAG_SETTLED] = True
    hero.quest_flags[FLAG_QUIET] = True
    hero.quest_flags["soft_ledger_cut_read"] = True
    assert reconcile_silt_heart_ledger_hush(hero)
    assert hero.quest_flags.get(FLAG_SOFT_LEDGER_HUSH)
    assert not reconcile_silt_heart_ledger_hush(hero)


def test_silt_quiet_path_softens_nib_potion_via_ledger_hush():
    from app.engine.economy_balance import (
        HEALING_POTION_PRICE_GP,
        SILT_HEART_LEDGER_HUSH_DISCOUNT_GP,
        healing_potion_price_gp,
    )
    from app.engine.silt_heart_echo import FLAG_QUIET, FLAG_SETTLED, FLAG_SOFT_LEDGER_HUSH

    base = healing_potion_price_gp({})
    assert base == HEALING_POTION_PRICE_GP
    hush_flags = {
        FLAG_SETTLED: True,
        FLAG_QUIET: True,
        FLAG_SOFT_LEDGER_HUSH: True,
        "soft_ledger_cut_read": True,
    }
    assert healing_potion_price_gp(hush_flags) == HEALING_POTION_PRICE_GP - SILT_HEART_LEDGER_HUSH_DISCOUNT_GP


def test_echo_bound_softens_river_persuasion_after_silt_named():
    flags = {
        "echo_ward_complete": True,
        "waterway_silt_heart_named": True,
        "echo_ward_bound": True,
    }
    base = persuade_river_dc({})
    bound = persuade_river_dc(flags)
    assert bound < base