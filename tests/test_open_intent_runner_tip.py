"""Open Intent honesty — mercy runner fence search + packing-slip press."""

from __future__ import annotations

import pytest

from app.director.lite_interpreter import lite_interpret
from app.director.market_open_intent import classify_market_approach
from app.director.scene_package import build_scene_package
from app.engine.bandit_moral_aftermath import PACKING_SLIP_ITEM
from app.engine.service import GameEngine

MARKET = "The Goblin Market"
SEARCH = "market.search_runner_cache"
PRESS = "market.press_runner_slip"


def _hero_at_market(**flags: bool):
    game = GameEngine()
    hero = game.create_character(1, "Runner Tip", "human", "rogue")
    hero.location = MARKET
    hero.quest_flags.update(flags)
    return game, hero


@pytest.mark.parametrize(
    "phrase,approach",
    [
        ("search the loose fence board behind Nib", "search_runner"),
        ("Look behind Nib's stall at the fence board", "search_runner"),
        ("Search the loose plank for the runner tip", "search_runner"),
        ("Prohledej volné prkno za Nibem", "search_runner"),
        ("Prohlédnu desku za stánkem", "search_runner"),
        ("Prohledám volné prkno plotu", "search_runner"),
        ("show Nib the runner's packing slip", "press_runner_slip"),
        ("Press Nib with the green-hand packing slip", "press_runner_slip"),
        ("Ukážu Nibovi balicí lístek běžce", "press_runner_slip"),
        ("Donutím Niba přiznat zelenou ruku lístkem", "press_runner_slip"),
        ("inspect Nib's stall", "inspect_stall"),
    ],
)
def test_classify_runner_tip_approaches(phrase, approach):
    assert classify_market_approach(phrase) == approach


def test_classify_post_invent_case_fence_not_legacy_search_runner():
    """Post-brass creative casing must reach engine skill checks, not spent runner chip."""
    assert classify_market_approach("case Nib's fence for another runner angle") is None


@pytest.mark.parametrize(
    "phrase,language",
    [
        ("search the loose fence board behind Nib", "en"),
        ("Look behind Nib's stall at the fence board", "en"),
        ("Check the fence board for the packing slip", "en"),
        ("Prohledej volné prkno za Nibem", "cs"),
        ("Prohlédnu desku za stánkem", "cs"),
        ("Prohledám volné prkno plotu", "cs"),
        ("Hledám schovanou skrýš za Nibovým stánkem", "cs"),
    ],
)
def test_natural_search_runner_binds(phrase, language):
    _, hero = _hero_at_market(mc_helped_bandit=True)
    pkg = build_scene_package(hero)
    assert SEARCH in {row["interaction_id"] for row in pkg["interactions"]}
    proposal = lite_interpret(phrase, pkg, language=language)
    assert proposal is not None
    assert proposal.interaction_id == SEARCH
    assert proposal.needs_clarification is False


@pytest.mark.parametrize(
    "phrase,language",
    [
        ("show Nib the runner's packing slip", "en"),
        ("Press Nib with the green-hand packing slip", "en"),
        ("Make Nib admit the green hand with the slip", "en"),
        ("Ukážu Nibovi balicí lístek běžce", "cs"),
        ("Ukazu Nibovi lístek z prkna", "cs"),
        ("Donutím Niba přiznat zelenou ruku lístkem", "cs"),
        ("Předložím Nibovi balicí lístek", "cs"),
    ],
)
def test_natural_press_runner_slip_binds(phrase, language):
    _, hero = _hero_at_market(mc_bandit_runner_cache_found=True)
    hero.inventory.append(PACKING_SLIP_ITEM)
    pkg = build_scene_package(hero)
    assert PRESS in {row["interaction_id"] for row in pkg["interactions"]}
    proposal = lite_interpret(phrase, pkg, language=language)
    assert proposal is not None
    assert proposal.interaction_id == PRESS
    assert proposal.needs_clarification is False


def test_search_runner_resolves_without_clarifying_to_stall():
    game, hero = _hero_at_market(mc_helped_bandit=True)
    before = dict(hero.quest_flags)
    pkg = build_scene_package(hero)
    proposal = lite_interpret("Prohledej volné prkno za Nibem", pkg, language="cs")
    assert proposal is not None
    assert proposal.interaction_id == SEARCH
    assert proposal.needs_clarification is False
    result, _ = game.resolve_action(hero, proposal.normalized_action, None)
    assert result.state_changed is True
    assert hero.quest_flags.get("mc_bandit_runner_cache_found") is True
    assert any(PACKING_SLIP_ITEM.casefold() == item.casefold() for item in hero.inventory)
    assert before.get("mc_bandit_runner_cache_found") is not True
