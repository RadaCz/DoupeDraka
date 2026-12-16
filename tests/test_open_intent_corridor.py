"""Location-scoped Open Intent — Sunken Corridor free text → existing handlers."""

from __future__ import annotations

import asyncio
from dataclasses import asdict

import pytest

from app.director.corridor_open_intent import (
    classify_corridor_approach,
)
from app.director.interpret import interpret_player_text
from app.director.lite_interpreter import lite_interpret
from app.director.scene_package import build_scene_package
from app.db import decode_character_state, encode_character_state
from app.engine.equipment import load_character_state
from app.engine.models import CharacterState
from app.engine.service import GameEngine
from app.settings import get_settings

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
        ("Follow the wet footprints toward the shrine.", "follow_tracks"),
        ("Follow the tracks to the shrine.", "follow_tracks"),
        ("Následuju mokré stopy ke svatyni.", "follow_tracks"),
        ("Půjdu po stopách ke svatyni.", "follow_tracks"),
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
    rng_before = game.rng.getstate()

    interpreted = asyncio.run(
        interpret_player_text(
            "Zkusím tu něco udělat.",
            hero,
            narration_tier="lite",
            settings=get_settings(),
            language="cs",
        )
    )

    assert interpreted.kind == "clarification"
    assert interpreted.proposal is not None
    assert interpreted.proposal.interaction_id is None
    assert hero.quest_flags == before
    assert game.rng.getstate() == rng_before


@pytest.mark.asyncio
@pytest.mark.parametrize(
    ("phrase", "language"),
    [
        ("Follow the wet footprints toward the shrine.", "en"),
        ("Follow the tracks to the shrine.", "en"),
        ("Následuju mokré stopy ke svatyni.", "cs"),
        ("Půjdu po stopách ke svatyni.", "cs"),
    ],
)
async def test_following_unlogged_tracks_clarifies_without_inspecting_or_rolling(phrase, language):
    game, hero = _hero_at_corridor()
    flags_before = dict(hero.quest_flags)
    rng_before = game.rng.getstate()

    interpreted = await interpret_player_text(
        phrase,
        hero,
        narration_tier="lite",
        settings=get_settings(),
        language=language,
    )

    assert interpreted.kind == "clarification"
    assert interpreted.proposal is not None
    assert interpreted.proposal.interaction_id is None
    message = interpreted.player_message.casefold()
    if language == "en":
        assert "study" in message or "inspect" in message
    else:
        assert "prohléd" in message or "prohled" in message
    assert "disc_track_sunken_corridor" not in hero.quest_flags
    assert hero.quest_flags == flags_before
    assert game.rng.getstate() == rng_before


@pytest.mark.asyncio
@pytest.mark.parametrize(
    ("phrase", "language"),
    [
        ("Follow the wet footprints toward the shrine.", "en"),
        ("Follow the tracks to the shrine.", "en"),
        ("Následuju mokré stopy ke svatyni.", "cs"),
        ("Půjdu po stopách ke svatyni.", "cs"),
    ],
)
async def test_following_logged_tracks_reaches_existing_travel_resolver(phrase, language):
    game, hero = _hero_at_corridor(disc_track_sunken_corridor=True)
    before_location = hero.location

    interpreted = await interpret_player_text(
        phrase,
        hero,
        narration_tier="lite",
        settings=get_settings(),
        language=language,
    )

    assert interpreted.kind == "normalized"
    assert interpreted.proposal is not None
    assert interpreted.proposal.interaction_id == "corridor.follow_tracks_to_shrine"
    assert interpreted.proposal.intent_kind == "travel"
    assert interpreted.action_text == "travel to The Shrine of the Forgotten"
    turn, _ = game.resolve_action(hero, interpreted.action_text, None)

    assert turn.state_changed
    assert before_location == CORRIDOR
    assert hero.location == "The Shrine of the Forgotten"
    assert "The Shrine of the Forgotten" in hero.visited_locations

    restored = load_character_state(decode_character_state(encode_character_state(asdict(hero))))
    restored_scene = build_scene_package(restored)
    assert restored.location == "The Shrine of the Forgotten"
    assert "The Shrine of the Forgotten" in restored.visited_locations
    assert restored_scene is not None
    assert restored_scene["location_id"] == "The Shrine of the Forgotten"


def test_stalker_specific_trail_keeps_its_existing_route():
    _, hero = _hero_at_corridor(mara_warned=True, stalker_trail_found=True)
    pkg = build_scene_package(hero)

    proposal = lite_interpret("Follow the stalker's trail to the shrine.", pkg, language="en")

    assert proposal is not None
    assert proposal.interaction_id == "corridor.follow_stalker_trail"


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
