"""Market → Shrine ledger continuity after Bandit evidence."""

from __future__ import annotations

from app.director.scene_package import build_scene_package
from app.engine.chapter_one_prep import FLAG_VAULT_BRIEFED_BANDITS
from app.engine.discoveries import exhausted_revisit_guidance, clue_flag, location_slug, track_flag
from app.engine.nib_ledger_bargain import (
    FLAG_NIB_LEDGER_BARGAIN_GOLD,
    FLAG_NIB_LEDGER_BARGAIN_RESOLVED,
    NIB_LEDGER_COMPENSATION_GP,
)
from app.engine.service import GameEngine

MARKET = "The Goblin Market"
SHRINE = "The Shrine of the Forgotten"
LEDGER = "Shrine goods ledger"
GOLD_ACTION = "demand 5 gp compensation from Nib for the ledger"


def _market_hero(**flag_overrides):
    game = GameEngine()
    hero = game.create_character(1, "Courier", "human", "fighter")
    hero.location = MARKET
    hero.quest_flags["bandit_shrine_evidence"] = True
    hero.quest_flags.update(flag_overrides)
    hero.inventory.append(LEDGER)
    return game, hero


def _ids(pkg) -> set[str]:
    return {s["interaction_id"] for s in pkg["ui_suggestions"]}


def test_after_nib_gold_ledger_remains_and_shrine_chip_appears():
    game, hero = _market_hero(bell_quest_complete=True, vault_hint_given=True)
    gold0 = hero.gold
    result, _ = game.resolve_action(hero, GOLD_ACTION, None)
    assert result.state_changed
    assert hero.gold == gold0 + NIB_LEDGER_COMPENSATION_GP
    assert LEDGER in hero.inventory
    assert hero.quest_flags.get(FLAG_NIB_LEDGER_BARGAIN_RESOLVED)
    assert hero.quest_flags.get(FLAG_NIB_LEDGER_BARGAIN_GOLD)
    joined = " ".join(result.events).casefold()
    assert "caldus" in joined or "shrine" in joined
    assert "pack" in joined or "yours" in joined or "remain" in joined

    pkg = build_scene_package(hero)
    ids = _ids(pkg)
    assert "market.confront_ledger" not in ids
    assert "market.take_ledger_to_shrine" in ids
    travel = next(s for s in pkg["ui_suggestions"] if s["interaction_id"] == "market.take_ledger_to_shrine")
    assert travel["action"].casefold() == "travel to the shrine of the forgotten"


def test_market_to_shrine_travel_then_caldus_briefing():
    game, hero = _market_hero(bell_quest_complete=True, vault_unlocked=True)
    game.resolve_action(hero, GOLD_ACTION, None)
    travel, _ = game.resolve_action(hero, "travel to The Shrine of the Forgotten", None)
    assert travel.state_changed
    assert hero.location == SHRINE
    assert LEDGER in hero.inventory

    pkg = build_scene_package(hero)
    assert "shrine.present_bandit_ledger" in _ids(pkg)

    brief, _ = game.resolve_action(hero, "talk to Caldus about the bandit ledger", None)
    assert brief.state_changed
    assert hero.quest_flags.get(FLAG_VAULT_BRIEFED_BANDITS)
    assert LEDGER in hero.inventory
    assert "bell chorus" in " ".join(brief.events).casefold()

    pkg2 = build_scene_package(hero)
    assert "shrine.present_bandit_ledger" not in _ids(pkg2)
    # Returning to market should no longer push the shrine ledger chip.
    hero.location = MARKET
    assert "market.take_ledger_to_shrine" not in _ids(build_scene_package(hero))


def test_early_caldus_without_bell_does_not_brief():
    game, hero = _market_hero(bell_quest_complete=False)
    hero.location = SHRINE
    result, _ = game.resolve_action(hero, "show Caldus the bandit ledger", None)
    assert not result.state_changed
    assert not hero.quest_flags.get(FLAG_VAULT_BRIEFED_BANDITS)
    assert LEDGER in hero.inventory


def test_skip_nib_still_offers_shrine_path_when_ready():
    _, hero = _market_hero(bell_quest_complete=True, vault_hint_given=True)
    assert not hero.quest_flags.get(FLAG_NIB_LEDGER_BARGAIN_RESOLVED)
    pkg = build_scene_package(hero)
    ids = _ids(pkg)
    assert "market.confront_ledger" in ids
    assert "market.take_ledger_to_shrine" in ids


def test_exhausted_market_guidance_points_to_caldus_after_bargain():
    _, hero = _market_hero(
        bell_quest_complete=True,
        vault_hint_given=True,
        nib_ledger_bargain_resolved=True,
        nib_ledger_bargain_gold=True,
    )
    slug = location_slug(MARKET)
    hero.quest_flags[track_flag(slug)] = True
    hero.quest_flags[clue_flag(slug)] = True
    text = exhausted_revisit_guidance(hero).casefold()
    assert "caldus" in text or "shrine" in text
