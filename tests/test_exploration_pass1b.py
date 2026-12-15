"""Alpha Gameplay Pass 1B — authored discovery loop vs D6 danger."""

from __future__ import annotations

import copy

import pytest

from app.api import character_api_payload
from app.director.aliases import match_interaction_ids
from app.director.chapter_one_catalog import RIVER
from app.director.chapter_one_scenes import SHRINE
from app.director.lite_interpreter import lite_interpret
from app.director.scene_package import build_scene_package
from app.engine.cellar_passage import FLAG_NOISE, FLAG_OPENED, try_cellar_panel_action
from app.engine.combat_effects import VAULT_HAZARD_FLAG
from app.engine.discoveries import (
    FLAG_RIVER_CHAIN_SECURED,
    FLAG_RIVER_CHAIN_SLIPPED,
    clue_flag,
    location_slug,
    track_flag,
    try_focused_inspect,
    try_river_chain_secure,
)
from app.engine.locations import LOCATIONS
from app.engine.moral_choices import get_moral_choice_for_location, try_moral_choice
from app.engine.models import RollResult
from app.engine.service import ENCOUNTER_TRIGGER, GameEngine

CELLAR = "The Whispering Cellar"


def _hero(game: GameEngine | None = None, location: str = "The Shrine of the Forgotten"):
    game = game or GameEngine()
    hero = game.create_character(1, "Hero", "human", "fighter")
    hero.location = location
    return game, hero


def _safe_roll(total: int):
    def _roll(dice, modifier=0, critical=False):
        return RollResult(dice, (total,), modifier, total + modifier)

    return _roll


def test_first_explore_grants_track_without_d6_track_roll():
    game, hero = _hero(location=CELLAR)
    game.roll = _safe_roll(4)
    result, monster = game.resolve_action(hero, "search the cellar", None)
    assert monster is None
    slug = location_slug(CELLAR)
    assert hero.quest_flags.get(track_flag(slug))
    assert result.state_changed
    assert any("new discovery" in e.casefold() for e in result.events)


def test_second_explore_grants_clue_deterministically():
    game, hero = _hero(location=CELLAR)
    slug = location_slug(CELLAR)
    hero.quest_flags[track_flag(slug)] = True
    game.roll = _safe_roll(4)
    result, _ = game.resolve_action(hero, "explore", None)
    assert hero.quest_flags.get(clue_flag(slug))
    assert result.state_changed


def test_explore_after_all_discoveries_uses_atmosphere_not_fake_clue():
    game, hero = _hero(location=CELLAR)
    slug = location_slug(CELLAR)
    hero.quest_flags[track_flag(slug)] = True
    hero.quest_flags[clue_flag(slug)] = True
    game.roll = _safe_roll(4)
    result, _ = game.resolve_action(hero, "explore", None)
    assert not result.state_changed
    joined = " ".join(result.events).casefold()
    assert "nothing new stands out" in joined


def test_focused_inspect_runs_inside_explore_before_d6():
    game, hero = _hero(location=CELLAR)
    game.roll = _safe_roll(4)
    result, _ = game.resolve_action(hero, "examine the stone panel", None)
    assert hero.quest_flags.get("cellar_panel_marked")
    assert result.state_changed
    assert not any("exploration roll" in e.casefold() for e in result.events)


def test_d6_encounter_pipeline_unchanged_trigger():
    assert ENCOUNTER_TRIGGER == 1
    game, hero = _hero(location=CELLAR)
    slug = location_slug(CELLAR)
    hero.quest_flags[track_flag(slug)] = True
    hero.quest_flags[clue_flag(slug)] = True
    game.roll = _safe_roll(ENCOUNTER_TRIGGER)
    _, monster = game.resolve_action(hero, "explore", None)
    assert monster is not None
    assert hero.in_combat


def test_exploration_roll_journal_line_matches_play_ui_parser():
    """Play UI reads `Exploration roll: N on a six-sided die.` from journal events."""
    game, hero = _hero(location=CELLAR)
    slug = location_slug(CELLAR)
    hero.quest_flags[track_flag(slug)] = True
    hero.quest_flags[clue_flag(slug)] = True
    game.roll = _safe_roll(3)
    result, monster = game.resolve_action(hero, "search the cellar", None)
    assert monster is None
    # d6=3 → secondary 1d4 gold when primary discoveries are exhausted.
    assert any(
        event == "Exploration roll: 3 on a six-sided die."
        for event in result.events
    )


def test_cellar_noise_still_forces_encounter_on_next_explore():
    game, hero = _hero(location=CELLAR)
    hero.quest_flags["cellar_panel_marked"] = True
    hero.quest_flags[FLAG_NOISE] = True
    game.roll = _safe_roll(4)
    _, monster = game.resolve_action(hero, "explore", None)
    assert monster is not None


def test_moral_choice_not_repeatable():
    game, hero = _hero()
    choice = get_moral_choice_for_location(hero.location)
    assert choice
    hero.quest_flags[choice.flag_key] = True
    hero.quest_flags["mc_respected_altar"] = True
    again = try_moral_choice(hero, "respect the altar")
    assert again is None


def test_river_chain_failure_no_combat():
    game, hero = _hero(location=RIVER)
    slug = location_slug(RIVER)
    hero.quest_flags[clue_flag(slug)] = True
    game.roll = _safe_roll(5)

    def _fail_check(_character, skill, dc, **kwargs):
        assert skill == "Athletics"
        return game.roll("1d20", 0), False, ""

    game.skill_check = _fail_check
    result = try_river_chain_secure(game, hero, "secure the ferry chain")
    assert result and result.state_changed
    assert hero.quest_flags.get(FLAG_RIVER_CHAIN_SLIPPED)
    assert not hero.in_combat
    assert not hero.quest_flags.get(FLAG_RIVER_CHAIN_SECURED)


def test_river_scene_stages_chain_interactions():
    _, hero = _hero(location=RIVER)
    pkg = build_scene_package(hero)
    assert pkg
    ids = {i["interaction_id"] for i in pkg["interactions"]}
    assert "river.inspect_chain" in ids
    slug = location_slug(RIVER)
    hero.quest_flags[clue_flag(slug)] = True
    pkg2 = build_scene_package(hero)
    ids2 = {i["interaction_id"] for i in pkg2["interactions"]}
    assert "river.secure_chain" in ids2
    assert "river.inspect_chain" not in ids2


def test_lite_maps_czech_chain_inspect():
    _, hero = _hero(location=RIVER)
    pkg = build_scene_package(hero)
    allowed = {i["interaction_id"] for i in pkg["interactions"]}
    hits = match_interaction_ids("Prohlédnu si řetěz.", allowed)
    assert hits and hits[0][0] == "river.inspect_chain"


def test_search_the_chain_is_object_focused_not_generic():
    _, hero = _hero(location=RIVER)
    result = try_focused_inspect(hero, "search the chain")
    assert result and result.state_changed
    assert hero.quest_flags.get(clue_flag(location_slug(RIVER)))


def test_prozkoumej_retez_czech_object_inspect():
    _, hero = _hero(location=RIVER)
    result = try_focused_inspect(hero, "prozkoumej řetěz")
    assert result and result.state_changed


def test_generic_search_area_does_not_trigger_chain_discovery():
    _, hero = _hero(location=RIVER)
    assert try_focused_inspect(hero, "search the area") is None


def test_market_rumor_single_path_via_clue_flag():
    _, hero = _hero(location="The Goblin Market")
    result = try_focused_inspect(hero, "inspect Nib's stall")
    assert result and result.state_changed
    slug = location_slug("The Goblin Market")
    assert hero.quest_flags.get(clue_flag(slug))
    assert hero.quest_flags.get("bell_market_rumor")
    again = try_focused_inspect(hero, "inspect Nib's stall")
    assert again and not again.state_changed


def test_river_secure_success_then_idempotent():
    game, hero = _hero(location=RIVER)
    slug = location_slug(RIVER)
    hero.quest_flags[clue_flag(slug)] = True

    def _pass_check(_character, skill, dc, **kwargs):
        return game.roll("1d20", 10), True, ""

    game.skill_check = _pass_check
    first = try_river_chain_secure(game, hero, "secure the ferry chain")
    assert first and first.state_changed
    assert hero.quest_flags.get(FLAG_RIVER_CHAIN_SECURED)
    second = try_river_chain_secure(game, hero, "secure the ferry chain")
    assert second and not second.state_changed


def test_river_secure_failure_sets_slip_once():
    game, hero = _hero(location=RIVER)
    slug = location_slug(RIVER)
    hero.quest_flags[clue_flag(slug)] = True

    calls = 0

    def _fail_check(_character, skill, dc, **kwargs):
        nonlocal calls
        calls += 1
        return game.roll("1d20", 2), False, ""

    game.skill_check = _fail_check
    first = try_river_chain_secure(game, hero, "secure the ferry chain")
    assert first and first.state_changed
    assert hero.quest_flags.get(FLAG_RIVER_CHAIN_SLIPPED)
    second = try_river_chain_secure(game, hero, "secure the ferry chain")
    assert second and not second.state_changed
    assert calls == 1


def test_river_discovery_leads_to_secure_interaction_in_scene_package():
    _, hero = _hero(location=RIVER)
    pkg = build_scene_package(hero)
    assert "river.inspect_chain" in {i["interaction_id"] for i in pkg["interactions"]}
    slug = location_slug(RIVER)
    hero.quest_flags[clue_flag(slug)] = True
    pkg2 = build_scene_package(hero)
    ids = {i["interaction_id"] for i in pkg2["interactions"]}
    assert "river.secure_chain" in ids
    assert "river.inspect_chain" not in ids


def test_legacy_disc_flags_still_valid():
    slug = location_slug(CELLAR)
    assert track_flag(slug) == "disc_track_whispering_cellar"
    assert clue_flag(slug) == "disc_clue_whispering_cellar"
    assert CELLAR in LOCATIONS


def _ui_ids(pkg: dict) -> set[str]:
    return {s["interaction_id"] for s in pkg["ui_suggestions"]}


def test_cellar_open_passage_replaces_panel_actions():
    game, hero = _hero(location=CELLAR)
    hero.quest_flags["cellar_panel_opened"] = True
    pkg = build_scene_package(hero)
    ids = _ui_ids(pkg)
    assert "cellar.passage_to_corridor" in ids
    assert "cellar.inspect_panel" not in ids
    assert "cellar.panel_force" not in ids
    result, monster = game.resolve_action(hero, "travel to The Sunken Corridor", None)
    assert monster is None
    assert hero.location == "The Sunken Corridor"


def test_shrine_moral_chips_follow_quest_and_resolution():
    _, hero = _hero(location=SHRINE)
    pkg = build_scene_package(hero)
    assert "shrine.altar_take" not in _ui_ids(pkg)
    hero.quest_flags["bell_quest_accepted"] = True
    pkg2 = build_scene_package(hero)
    assert "shrine.altar_take" in _ui_ids(pkg2)
    choice = get_moral_choice_for_location(SHRINE)
    assert choice
    try_moral_choice(hero, "respect the altar")
    pkg3 = build_scene_package(hero)
    assert "shrine.altar_take" not in _ui_ids(pkg3)


def test_market_bell_ask_only_after_quest_accepted():
    _, hero = _hero(location="The Goblin Market")
    pkg = build_scene_package(hero)
    assert "market.ask_nib_bell" not in _ui_ids(pkg)
    hero.quest_flags["bell_quest_accepted"] = True
    pkg2 = build_scene_package(hero)
    assert "market.ask_nib_bell" in _ui_ids(pkg2)
    proposal = lite_interpret("ask Nib about the shrine bell", pkg2)
    assert proposal and proposal.interaction_id == "market.ask_nib_bell"


def test_vault_prisoner_ui_follows_hazard_flag():
    _, hero = _hero(location="The Vault of Echoes")
    pkg = build_scene_package(hero)
    assert "vault.free_prisoner" not in _ui_ids(pkg)
    hero.quest_flags[VAULT_HAZARD_FLAG] = True
    pkg2 = build_scene_package(hero)
    assert "vault.free_prisoner" in _ui_ids(pkg2)


def test_bandit_help_chip_waits_for_camp_engagement():
    _, hero = _hero(location="The Bandit Camp")
    pkg = build_scene_package(hero)
    assert "bandit.help_wounded" not in _ui_ids(pkg)
    assert "bandit.refuse_wounded" not in _ui_ids(pkg)
    hero.quest_flags["bandit_bounty_read"] = True
    pkg2 = build_scene_package(hero)
    assert "bandit.help_wounded" in _ui_ids(pkg2)
    assert "bandit.refuse_wounded" in _ui_ids(pkg2)


def test_free_text_focused_inspect_refreshes_scene_package_payload():
    game, hero = _hero(location=CELLAR)
    result, _ = game.resolve_action(hero, "inspect the stone panel", None)
    assert result.state_changed
    payload = character_api_payload(hero)
    assert payload["scene_package"]["location_id"] == CELLAR
    ids = {s["interaction_id"] for s in payload["scene_package"]["ui_suggestions"]}
    assert "cellar.panel_force" in ids
    assert "cellar.inspect_panel" not in ids


def test_post_combat_scene_package_offers_exploration_not_boss_deck():
    game, hero = _hero(location=CELLAR)
    slug = location_slug(CELLAR)
    hero.quest_flags[track_flag(slug)] = True
    hero.quest_flags[clue_flag(slug)] = True
    game.roll = _safe_roll(ENCOUNTER_TRIGGER)
    _, monster = game.resolve_action(hero, "explore", None)
    assert monster and hero.in_combat
    hero.in_combat = False
    hero.combatant = None
    pkg = build_scene_package(hero)
    assert pkg
    ids = _ui_ids(pkg)
    assert "explore.survey" in ids
    assert "cellar.inspect_panel" in ids or "cellar.panel_force" in ids
