"""Location-scoped Open Intent — Sunken Corridor free text → existing handlers."""

from __future__ import annotations

import pytest

from app.director.corridor_open_intent import (
    classify_corridor_approach,
    corridor_open_intent_proposal,
)
from app.director.lite_interpreter import lite_interpret
from app.director.scene_package import build_scene_package
from app.engine.models import CharacterState
from app.engine.service import GameEngine

CORRIDOR = "The Sunken Corridor"


def _hero_at_corridor(**flags: bool) -> tuple[GameEngine, CharacterState]:
    game = GameEngine()
    hero = game.create_character(1, "Corridor Intent", "human", "rogue")
    hero.location = CORRIDOR
    for key, value in flags.items():
        hero.quest_flags[key] = value
    return game, hero


@pytest.mark.parametrize(
    "phrase,approach",
    [
        ("Prohlédnu mokré stopy na kamenech.", "tracks"),
        ("Studuju ty otisky u zdi.", "tracks"),
        ("I'll inspect the wet footprints.", "tracks"),
        ("I study the tracks along the flooded stones.", "tracks"),
        ("Poslouchám vodu ve škvíře.", "listen_water"),
        ("Přiložím ucho k vodě.", "listen_water"),
        ("I listen to the water.", "listen_water"),
        ("I put my ear to the waterway.", "listen_water"),
        ("Poslouchám, jestli se blíží stalker.", "stalker"),
        ("Naslouchám nebezpečí ve vodě.", "stalker"),
        ("I listen for the waterway stalker.", "stalker"),
        ("I face the stalker in the flooded corridor.", "stalker"),
        ("Sleduju stopu ke svatyni.", "follow_trail"),
        ("Follow the stalker's trail to the shrine.", "follow_trail"),
        ("Půjdu po vodní cestě k řece.", "follow_waterway"),
        ("I'll follow the waterway to the Underground River.", "follow_waterway"),
        ("Zkusím tu něco udělat.", "ambiguous"),
        ("What should I do about the water?", "ambiguous"),
        ("talk to Mara", None),
        ("travel to The Goblin Market", None),
    ],
)
def test_classify_corridor_approaches_cs_en(phrase, approach):
    assert classify_corridor_approach(phrase) == approach


def test_lite_maps_corridor_listen_and_tracks_before_warning():
    _, hero = _hero_at_corridor()
    pkg = build_scene_package(hero)

    listen = lite_interpret("Poslouchám vodu ve škvíře.", pkg, language="cs")
    assert listen is not None
    assert listen.interaction_id == "corridor.listen_water"
    assert listen.needs_clarification is False

    tracks = lite_interpret("I'll inspect the wet footprints.", pkg, language="en")
    assert tracks is not None
    assert tracks.interaction_id == "corridor.inspect_tracks"


def test_lite_maps_stalker_and_waterway_after_mara_warning():
    _, hero = _hero_at_corridor(mara_warned=True)
    pkg = build_scene_package(hero)
    assert "corridor.face_stalker" in {row["interaction_id"] for row in pkg["interactions"]}

    stalker = lite_interpret("I listen for the waterway stalker.", pkg, language="en")
    assert stalker is not None
    assert stalker.interaction_id == "corridor.face_stalker"

    river = lite_interpret("Půjdu po vodní cestě k řece.", pkg, language="cs")
    assert river is not None
    assert river.interaction_id == "corridor.follow_waterway"


def test_ambiguous_corridor_intent_asks_without_mutation():
    game, hero = _hero_at_corridor()
    before = dict(hero.quest_flags)
    pkg = build_scene_package(hero)
    proposal = corridor_open_intent_proposal("Zkusím tu něco udělat.", pkg, language="cs")
    assert proposal is not None
    assert proposal.needs_clarification is True
    assert proposal.interaction_id is None

    result, _ = game.resolve_action(hero, "Zkusím tu něco udělat.", None)
    # Clarification / narrative paths must not invent corridor progress.
    assert hero.quest_flags == before or not result.state_changed or (
        not hero.quest_flags.get("mara_warned") and not hero.quest_flags.get("heard_waterway_danger")
    )


def test_engine_resolves_normalized_listen_from_open_intent():
    """Natural CS phrase → Lite proposal → existing focused-inspect handler."""
    from app.engine.discoveries import try_focused_inspect

    game, hero = _hero_at_corridor()
    pkg = build_scene_package(hero)
    proposal = lite_interpret("Poslouchám vodu ve škvíře.", pkg, language="cs")
    assert proposal is not None
    assert proposal.interaction_id == "corridor.listen_water"
    result = try_focused_inspect(hero, proposal.normalized_action)
    assert result is not None
    assert result.state_changed
    assert hero.quest_flags.get("heard_waterway_danger") or hero.quest_flags.get("mara_warned")
    assert game is not None
