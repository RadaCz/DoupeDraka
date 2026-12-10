"""Open Intent honesty — natural CS bandit help/refuse wording."""

from __future__ import annotations

import pytest

from app.director.lite_interpreter import lite_interpret
from app.director.scene_package import build_scene_package
from app.engine.service import GameEngine

CAMP = "The Bandit Camp"
HELP = "bandit.help_wounded"
REFUSE = "bandit.refuse_wounded"


def _hero_at_choice():
    game = GameEngine()
    hero = game.create_character(1, "Mercy CS", "human", "rogue")
    hero.location = CAMP
    hero.quest_flags["bandit_bounty_read"] = True
    hero.inventory.append("healing potion")
    return game, hero


@pytest.mark.parametrize(
    "phrase,language",
    [
        ("help the wounded bandit", "en"),
        ("give potion", "en"),
        ("Pomohu zraněnému", "cs"),
        ("Pomohu zraněnému lupiči", "cs"),
        ("Dám mu lektvar", "cs"),
        ("Vyléčím zraněného lupiče", "cs"),
    ],
)
def test_natural_bandit_help_binds(phrase, language):
    _, hero = _hero_at_choice()
    pkg = build_scene_package(hero)
    assert HELP in {row["interaction_id"] for row in pkg["interactions"]}
    proposal = lite_interpret(phrase, pkg, language=language)
    assert proposal is not None
    assert proposal.interaction_id == HELP
    assert proposal.needs_clarification is False
    assert proposal.narrative_only is False


@pytest.mark.parametrize(
    "phrase,language",
    [
        ("ignore the wounded bandit", "en"),
        ("refuse to help", "en"),
        ("Ignoruji zraněného", "cs"),
        ("Odmítnu zraněného", "cs"),
        ("Nechám ho", "cs"),
    ],
)
def test_natural_bandit_refuse_binds(phrase, language):
    _, hero = _hero_at_choice()
    pkg = build_scene_package(hero)
    assert REFUSE in {row["interaction_id"] for row in pkg["interactions"]}
    proposal = lite_interpret(phrase, pkg, language=language)
    assert proposal is not None
    assert proposal.interaction_id == REFUSE
    assert proposal.needs_clarification is False
    assert proposal.narrative_only is False


def test_cs_help_resolves_mercy_flag():
    game, hero = _hero_at_choice()
    pkg = build_scene_package(hero)
    proposal = lite_interpret("Dám mu lektvar", pkg, language="cs")
    assert proposal is not None
    assert proposal.interaction_id == HELP
    result, _ = game.resolve_action(hero, proposal.normalized_action, None)
    assert result.state_changed is True
    assert hero.quest_flags.get("mc_helped_bandit") is True


def test_cs_refuse_resolves_refuse_flag():
    game, hero = _hero_at_choice()
    pkg = build_scene_package(hero)
    proposal = lite_interpret("Ignoruji zraněného", pkg, language="cs")
    assert proposal is not None
    assert proposal.interaction_id == REFUSE
    result, _ = game.resolve_action(hero, proposal.normalized_action, None)
    assert result.state_changed is True
    assert hero.quest_flags.get("mc_refused_bandit") is True
