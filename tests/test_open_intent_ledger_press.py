"""Open Intent honesty — press / donutím ledger confront at Nib."""

from __future__ import annotations

import pytest

from app.director.lite_interpreter import lite_interpret
from app.director.market_open_intent import classify_market_approach
from app.director.scene_package import build_scene_package
from app.engine.service import GameEngine

MARKET = "The Goblin Market"
CONFRONT = "market.confront_ledger"


def _hero_with_ledger():
    game = GameEngine()
    hero = game.create_character(1, "Ledger Press", "human", "rogue")
    hero.location = MARKET
    hero.quest_flags["bandit_shrine_evidence"] = True
    hero.inventory.append("Shrine goods ledger")
    return game, hero


@pytest.mark.parametrize(
    "phrase,approach",
    [
        ("confront Nib with the ledger", "confront_ledger"),
        ("press Nib with the ledger", "confront_ledger"),
        ("press Nib with the shrine goods ledger", "confront_ledger"),
        ("Předložím Nibovi doklad", "confront_ledger"),
        ("Donutím Niba ledgerem", "confront_ledger"),
        ("Donutím Niba dokladem", "confront_ledger"),
        ("Přinutím Niba dokladem", "confront_ledger"),
    ],
)
def test_classify_ledger_press_approaches(phrase, approach):
    assert classify_market_approach(phrase) == approach


@pytest.mark.parametrize(
    "phrase,language",
    [
        ("confront Nib with the ledger", "en"),
        ("press Nib with the ledger", "en"),
        ("press Nib with the shrine goods ledger", "en"),
        ("Předložím Nibovi doklad", "cs"),
        ("Donutím Niba ledgerem", "cs"),
        ("Donutím Niba dokladem", "cs"),
        ("Přinutím Niba dokladem", "cs"),
    ],
)
def test_natural_ledger_press_binds(phrase, language):
    _, hero = _hero_with_ledger()
    pkg = build_scene_package(hero)
    assert CONFRONT in {row["interaction_id"] for row in pkg["interactions"]}
    proposal = lite_interpret(phrase, pkg, language=language)
    assert proposal is not None
    assert proposal.interaction_id == CONFRONT
    assert proposal.needs_clarification is False
    assert proposal.narrative_only is False


def test_press_ledger_resolves_without_clarifying_to_talk():
    game, hero = _hero_with_ledger()
    before = dict(hero.quest_flags)
    pkg = build_scene_package(hero)
    proposal = lite_interpret("press Nib with the ledger", pkg, language="en")
    assert proposal is not None
    assert proposal.interaction_id == CONFRONT
    result, _ = game.resolve_action(hero, proposal.normalized_action, None)
    assert result is not None
    # Confront may open bargains without always flipping a single flag — must not be narrative.
    assert proposal.narrative_only is False
    assert hero.quest_flags.get("bandit_shrine_evidence") is True
    assert before["bandit_shrine_evidence"] is True
    assert game is not None
