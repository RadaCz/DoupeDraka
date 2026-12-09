"""Open Intent honesty — natural CS/EN return-bell wording → shrine.return_bell."""

from __future__ import annotations

import pytest

from app.director.lite_interpreter import lite_interpret
from app.director.scene_package import build_scene_package
from app.engine.service import GameEngine

SHRINE = "The Shrine of the Forgotten"


def _hero_ready_to_return():
    game = GameEngine()
    hero = game.create_character(1, "BellReturn", "human", "rogue")
    hero.location = SHRINE
    hero.quest_flags.update(
        {
            "bell_quest_accepted": True,
            "bell_acquired": True,
            "bell_found": True,
        }
    )
    hero.inventory.append("Shrine Bell")
    return game, hero


@pytest.mark.parametrize(
    "phrase,language",
    [
        ("return the shrine bell to Caldus", "en"),
        ("Give the bell back to Caldus", "en"),
        ("Hand Caldus the shrine brass", "en"),
        ("I deliver the stolen bell to the shrine", "en"),
        ("Vrátím zvon Caldusovi", "cs"),
        ("Odevzdám ukradený zvon ve svatyni", "cs"),
        ("Předám Caldusovi svatynní zvon", "cs"),
    ],
)
def test_natural_return_bell_maps_from_wording(phrase, language):
    _, hero = _hero_ready_to_return()
    pkg = build_scene_package(hero)
    ids = {row["interaction_id"] for row in pkg["interactions"]}
    assert "shrine.return_bell" in ids
    assert "shrine.speak_caldus" not in ids
    proposal = lite_interpret(phrase, pkg, language=language)
    assert proposal is not None
    assert proposal.interaction_id == "shrine.return_bell"
    assert proposal.needs_clarification is False
    assert "bell" in proposal.normalized_action.casefold()


def test_natural_return_bell_completes_quest_and_clarification_does_not():
    game, hero = _hero_ready_to_return()
    pkg = build_scene_package(hero)
    proposal = lite_interpret("Give the bell back to Caldus", pkg, language="en")
    assert proposal and proposal.interaction_id == "shrine.return_bell"
    result, _ = game.resolve_action(hero, proposal.normalized_action, None)
    assert result.state_changed is True
    assert hero.quest_flags.get("bell_quest_complete") is True
    assert not any(item.casefold() == "shrine bell" for item in hero.inventory)

    game2, hero2 = _hero_ready_to_return()
    before_flags = dict(hero2.quest_flags)
    before_inv = list(hero2.inventory)
    before_gold = hero2.gold
    pkg2 = build_scene_package(hero2)
    clarify = lite_interpret("Something with Caldus", pkg2, language="en")
    assert clarify and clarify.needs_clarification
    assert clarify.interaction_id is None
    assert hero2.quest_flags == before_flags
    assert hero2.inventory == before_inv
    assert hero2.gold == before_gold
    assert not hero2.quest_flags.get("bell_quest_complete")
