"""Open Intent honesty — natural CS/EN green-hand ask → Caldus lore."""

from __future__ import annotations

import pytest

from app.director.lite_interpreter import lite_interpret
from app.director.scene_package import build_scene_package
from app.engine.discoveries import SHRINE_CLUE_FLAG
from app.engine.service import GameEngine

SHRINE = "The Shrine of the Forgotten"
ASK = "shrine.ask_green_hand"
STUDY = "shrine.study_map_fragment"


def _hero_green_ready():
    game = GameEngine()
    hero = game.create_character(1, "Green Intent", "human", "fighter")
    hero.location = SHRINE
    hero.quest_flags[SHRINE_CLUE_FLAG] = True
    return game, hero


@pytest.mark.parametrize(
    "phrase,language",
    [
        ("ask Caldus about the green hand", "en"),
        ("ask Caldus about the green hand fragment", "en"),
        ("Show Caldus the green map scrap", "en"),
        ("Tell Caldus about the green hand mark", "en"),
        ("Talk to Caldus about the green fragment", "en"),
        ("Zeptej se Calduse na zelenou ruku", "cs"),
        ("Zeptám se Calduse na zelenou ruku", "cs"),
        ("Ukážu Caldusovi zelený útržek mapy", "cs"),
        ("Ukazu Caldusovi zelený fragment", "cs"),
        ("Promluvím s Caldusem o zelené ruce", "cs"),
        ("Řeknu Caldusovi o zelené značce", "cs"),
        ("Zeptám se na zelenou ruku", "cs"),
        ("Co znamená zelená ruka, Caldusi?", "cs"),
    ],
)
def test_natural_ask_green_hand_binds(phrase, language):
    _, hero = _hero_green_ready()
    pkg = build_scene_package(hero)
    assert ASK in {row["interaction_id"] for row in pkg["interactions"]}

    proposal = lite_interpret(phrase, pkg, language=language)
    assert proposal is not None
    assert proposal.interaction_id == ASK
    assert proposal.needs_clarification is False
    assert "green hand" in (proposal.normalized_action or "").casefold()


@pytest.mark.parametrize(
    "phrase,language",
    [
        ("study the map fragment", "en"),
        ("Decipher the green hand fragment", "en"),
        ("Prostuduji útržek mapy", "cs"),
        ("Rozluštím zelený fragment", "cs"),
        ("Co znamená ten útržek?", "cs"),
    ],
)
def test_study_map_still_binds_without_caldus(phrase, language):
    _, hero = _hero_green_ready()
    pkg = build_scene_package(hero)
    assert STUDY in {row["interaction_id"] for row in pkg["interactions"]}
    proposal = lite_interpret(phrase, pkg, language=language)
    assert proposal is not None
    assert proposal.interaction_id == STUDY
    assert proposal.needs_clarification is False


def test_ask_green_hand_resolves_lore_flag():
    game, hero = _hero_green_ready()
    pkg = build_scene_package(hero)
    proposal = lite_interpret("Zeptám se Calduse na zelenou ruku", pkg, language="cs")
    assert proposal is not None
    assert proposal.interaction_id == ASK
    result, _ = game.resolve_action(hero, proposal.normalized_action, None)
    assert result.state_changed is True
    assert hero.quest_flags.get("green_hand_lore") is True
