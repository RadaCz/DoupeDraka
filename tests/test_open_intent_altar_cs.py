"""Open Intent honesty — natural CS/EN altar take/respect wording."""

from __future__ import annotations

import pytest

from app.director.lite_interpreter import lite_interpret
from app.director.scene_package import build_scene_package
from app.engine.service import GameEngine

SHRINE = "The Shrine of the Forgotten"
TAKE = "shrine.altar_take"
RESPECT = "shrine.altar_respect"


def _hero_at_shrine_choice():
    game = GameEngine()
    hero = game.create_character(1, "Altar Intent", "human", "rogue")
    hero.location = SHRINE
    hero.quest_flags["bell_quest_accepted"] = True
    return game, hero


@pytest.mark.parametrize(
    "phrase,language",
    [
        ("take gold", "en"),
        ("take the altar gold", "en"),
        ("pocket the coins", "en"),
        ("Vezmu zlato z oltáře", "cs"),
        ("Seberu zlato z oltáře", "cs"),
        ("Vezmu obětinu", "cs"),
        ("Ukradnu zlato z misky", "cs"),
    ],
)
def test_natural_altar_take_binds(phrase, language):
    _, hero = _hero_at_shrine_choice()
    pkg = build_scene_package(hero)
    assert TAKE in {row["interaction_id"] for row in pkg["interactions"]}
    proposal = lite_interpret(phrase, pkg, language=language)
    assert proposal is not None
    assert proposal.interaction_id == TAKE
    assert proposal.needs_clarification is False
    assert proposal.narrative_only is False


@pytest.mark.parametrize(
    "phrase,language",
    [
        ("leave the offering", "en"),
        ("leave the offering undisturbed", "en"),
        ("respect the altar", "en"),
        ("respect the offering bowl", "en"),
        ("Nechám obětinu na pokoji", "cs"),
        ("Nechám obětinu", "cs"),
        ("Respektuji misku", "cs"),
        ("Respektuj oltář", "cs"),
        ("Nesáhnu na obětinu", "cs"),
    ],
)
def test_natural_altar_respect_binds(phrase, language):
    _, hero = _hero_at_shrine_choice()
    pkg = build_scene_package(hero)
    assert RESPECT in {row["interaction_id"] for row in pkg["interactions"]}
    proposal = lite_interpret(phrase, pkg, language=language)
    assert proposal is not None
    assert proposal.interaction_id == RESPECT
    assert proposal.needs_clarification is False
    assert proposal.narrative_only is False


def test_cs_altar_take_resolves_flag():
    game, hero = _hero_at_shrine_choice()
    gold_before = hero.gold
    pkg = build_scene_package(hero)
    proposal = lite_interpret("Vezmu zlato z oltáře", pkg, language="cs")
    assert proposal is not None
    assert proposal.interaction_id == TAKE
    result, _ = game.resolve_action(hero, proposal.normalized_action, None)
    assert result.state_changed is True
    assert hero.quest_flags.get("mc_took_altar_gold") is True
    assert hero.gold > gold_before


def test_cs_altar_respect_resolves_flag():
    game, hero = _hero_at_shrine_choice()
    pkg = build_scene_package(hero)
    proposal = lite_interpret("Nechám obětinu na pokoji", pkg, language="cs")
    assert proposal is not None
    assert proposal.interaction_id == RESPECT
    result, _ = game.resolve_action(hero, proposal.normalized_action, None)
    assert result.state_changed is True
    assert hero.quest_flags.get("mc_respected_altar") is True
    assert hero.quest_flags.get("mc_took_altar_gold") is not True


def test_short_rest_does_not_bind_altar_take():
    _, hero = _hero_at_shrine_choice()
    pkg = build_scene_package(hero)
    proposal = lite_interpret("take a short rest", pkg, language="en")
    assert proposal is None or proposal.interaction_id != TAKE
