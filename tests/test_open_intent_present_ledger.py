"""Open Intent honesty — natural CS/EN present-bandit-ledger → Caldus briefing."""

from __future__ import annotations

import pytest

from app.director.lite_interpreter import lite_interpret
from app.director.scene_package import build_scene_package
from app.engine.service import GameEngine

SHRINE = "The Shrine of the Forgotten"
PRESENT = "shrine.present_bandit_ledger"


def _hero_ledger_ready():
    game = GameEngine()
    hero = game.create_character(1, "Ledger Intent", "human", "fighter")
    hero.location = SHRINE
    hero.quest_flags.update(
        {
            "bandit_shrine_evidence": True,
            "bell_quest_complete": True,
            "vault_hint_given": True,
            "vault_unlocked": True,
        }
    )
    return game, hero


@pytest.mark.parametrize(
    "phrase,language",
    [
        ("talk to Caldus about the bandit ledger", "en"),
        ("show Caldus the bandit ledger", "en"),
        ("Hand Caldus the shrine goods proof", "en"),
        ("Give Caldus the bandit ledger", "en"),
        ("Tell Caldus about the stolen shrine goods", "en"),
        ("Předložím Caldusovi banditský doklad", "cs"),
        ("Předložit Caldusovi banditský doklad", "cs"),
        ("Ukážu Caldusovi doklad z tábora", "cs"),
        ("Ukazu Caldusovi doklad z tábora", "cs"),
        ("Řeknu Caldusovi o ukradeném zboží ze svatyně", "cs"),
        ("Předám Caldusovi doklad banditů", "cs"),
        ("Předám Caldusovi účetní knihu", "cs"),
        ("Předložím Caldusovi účetní knihu", "cs"),
        ("Ukážu Caldusovi účetní knihu", "cs"),
        ("Dám Caldusovi banditský doklad", "cs"),
        ("Dám Caldusovi doklad", "cs"),
        ("Dej Caldusovi důkaz o ukradeném zboží", "cs"),
        ("Promluvím s Caldusem o banditském dokladu", "cs"),
        ("Ukážu Caldusovi lupičský doklad", "cs"),
        ("brief Caldus with the ledger", "en"),
        ("show ledger to Caldus", "en"),
        ("Caldus ledger briefing", "en"),
        ("ledger briefing for Caldus", "en"),
        ("bandit ledger briefing Caldus", "en"),
        ("briefing Caldus bandit ledger", "en"),
        ("Caldus bandit ledger talk", "en"),
        ("brífing Caldus doklad", "cs"),
        ("briefing doklad Caldus", "cs"),
    ],
)
def test_natural_present_ledger_binds(phrase, language):
    _, hero = _hero_ledger_ready()
    pkg = build_scene_package(hero)
    assert PRESENT in {row["interaction_id"] for row in pkg["interactions"]}

    proposal = lite_interpret(phrase, pkg, language=language)
    assert proposal is not None
    assert proposal.interaction_id == PRESENT
    assert proposal.needs_clarification is False
    assert "bandit ledger" in (proposal.normalized_action or "").casefold()


def test_present_ledger_clarifies_without_mutation_when_missing():
    game, hero = _hero_ledger_ready()
    hero.quest_flags.pop("bandit_shrine_evidence", None)
    before = dict(hero.quest_flags)
    pkg = build_scene_package(hero)
    assert PRESENT not in {row["interaction_id"] for row in pkg["interactions"]}

    proposal = lite_interpret("Ukážu Caldusovi doklad z tábora", pkg, language="cs")
    assert proposal is None or proposal.interaction_id != PRESENT
    assert hero.quest_flags == before
    assert game is not None
