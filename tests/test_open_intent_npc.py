"""Open Intent Phase 3 — natural NPC talk → existing talk handlers."""

from __future__ import annotations

import pytest

from app.director.chapter_one_catalog import CORRIDOR, MARKET, SHRINE
from app.director.lite_interpreter import lite_interpret
from app.director.npc_open_intent import classify_npc_open_intent, npc_open_intent_proposal
from app.director.scene_package import build_scene_package
from app.engine.service import GameEngine


def _hero(location: str, **flags):
    game = GameEngine()
    hero = game.create_character(1, "Npc Intent", "human", "fighter")
    hero.location = location
    hero.quest_flags.update(flags)
    return game, hero


@pytest.mark.parametrize(
    "phrase,kind",
    [
        ("Zeptám se Mary na nebezpečí ve vodě", "talk"),
        ("Varuji Maru před tím, co sleduje vodu", "talk"),
        ("Promluvím s Marou o řece", "talk"),
        ("Ask Mara about the waterway danger", "talk"),
        ("Warn Mara what I saw on the water", "talk"),
        ("I want to hear Mara's advice about the flooded path", "talk"),
        ("talk to Caldus", "talk"),
        ("Ask Caldus about the shrine bell", "talk"),
        ("Something with Mara", "ambiguous"),
        ("Co mám říct Maře?", "ambiguous"),
        ("inspect the wet footprints", None),
        ("travel to The Goblin Market", None),
    ],
)
def test_classify_npc_open_intent(phrase, kind):
    assert classify_npc_open_intent(phrase) == kind


@pytest.mark.parametrize(
    "phrase,language",
    [
        ("Zeptám se Mary na nebezpečí ve vodě", "cs"),
        ("Varuji Maru před tím, co sleduje vodu", "cs"),
        ("Promluvím s Marou o řece", "cs"),
        ("Ask Mara about the waterway danger", "en"),
        ("Warn Mara what I saw on the water", "en"),
        ("I want to hear Mara's advice about the flooded path", "en"),
    ],
)
def test_corridor_mara_topical_maps_to_talk(phrase, language):
    _, hero = _hero(CORRIDOR)
    pkg = build_scene_package(hero)
    proposal = lite_interpret(phrase, pkg, language=language)
    assert proposal is not None
    assert proposal.interaction_id == "corridor.talk_mara"
    assert proposal.needs_clarification is False
    assert proposal.narrative_only is False
    assert "talk to Mara" in proposal.normalized_action


def test_ambiguous_mara_intent_clarifies_without_mutation():
    game, hero = _hero(CORRIDOR)
    before_flags = dict(hero.quest_flags)
    pkg = build_scene_package(hero)
    proposal = npc_open_intent_proposal("Something with Mara", pkg, language="en")
    assert proposal is not None
    assert proposal.needs_clarification is True
    assert proposal.interaction_id is None
    assert hero.quest_flags == before_flags
    assert game is not None


@pytest.mark.parametrize(
    "location,phrase,language,fragment",
    [
        (SHRINE, "talk to Mara", "en", "Sunken Corridor"),
        (SHRINE, "Ask Mara about the river", "en", "Sunken Corridor"),
        (SHRINE, "Zeptám se Mary na nebezpečí", "cs", "Sunken Corridor"),
        (CORRIDOR, "talk to Caldus", "en", "Shrine"),
        (CORRIDOR, "Ask Caldus about the bell", "en", "Shrine"),
        (MARKET, "Warn Mara about the water", "en", "Sunken Corridor"),
    ],
)
def test_absent_npc_clarifies_instead_of_inventing(location, phrase, language, fragment):
    _, hero = _hero(location)
    before = dict(hero.quest_flags)
    pkg = build_scene_package(hero)
    proposal = lite_interpret(phrase, pkg, language=language)
    assert proposal is not None
    assert proposal.interaction_id is None
    assert proposal.needs_clarification is True
    assert fragment.casefold() in (proposal.clarification_question or "").casefold()
    assert hero.quest_flags == before


def test_engine_resolves_open_intent_mara_warning():
    game, hero = _hero(CORRIDOR)
    pkg = build_scene_package(hero)
    proposal = lite_interpret("Ask Mara about the waterway danger", pkg, language="en")
    assert proposal is not None
    assert proposal.interaction_id == "corridor.talk_mara"
    result, _ = game.resolve_action(hero, proposal.normalized_action, None)
    assert result is not None
    assert hero.quest_flags.get("mara_warned")
    assert hero.quest_flags.get("heard_waterway_danger")
    events = " ".join(result.events).casefold()
    assert "mara" in events
    assert "water" in events or "danger" in events or "river" in events


def test_clarification_path_does_not_warn_mara():
    game, hero = _hero(CORRIDOR)
    pkg = build_scene_package(hero)
    proposal = lite_interpret("Something with Mara", pkg, language="en")
    assert proposal and proposal.needs_clarification
    # Clarification proposals must not be executed as talk; flags stay clean.
    assert not hero.quest_flags.get("mara_warned")
    assert game is not None
