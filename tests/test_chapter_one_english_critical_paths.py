"""Master queue item 25 — English critical paths (Ch1 primary + Open Intent corridors)."""

from __future__ import annotations

import asyncio
import re

import pytest

from app.director.interpret import interpret_player_text
from app.engine.service import GameEngine
from app.settings import get_settings

_CZECH_DIACRITICS = re.compile(r"[áčďéěíňóřšťúůýžÁČĎÉĚÍŇÓŘŠŤÚŮÝŽ]")


def _assert_events_stay_english(events: list[str]) -> None:
    joined = "\n".join(events)
    assert _CZECH_DIACRITICS.search(joined) is None, joined


@pytest.mark.asyncio
async def test_en_cellar_inspect_primary_journey_no_czech_in_engine_events():
    game = GameEngine()
    hero = game.create_character(1, "EnPrimary", "human", "fighter")
    hero.location = "The Whispering Cellar"

    result = await interpret_player_text(
        "I examine the scratches around the stone panel.",
        hero,
        narration_tier="lite",
        settings=get_settings(),
        language="en",
    )
    assert result.kind == "normalized"
    turn, _ = game.resolve_action(hero, result.action_text, None)
    
    _assert_events_stay_english(turn.events)
    assert turn.state_changed


@pytest.mark.asyncio
async def test_en_sunken_corridor_tracks_open_intent_no_czech_in_engine_events():
    game = GameEngine()
    hero = game.create_character(1, "EnCorridor", "human", "rogue")
    hero.location = "The Sunken Corridor"

    result = await interpret_player_text(
        "I'll inspect the wet footprints.",
        hero,
        narration_tier="lite",
        settings=get_settings(),
        language="en",
    )
    assert result.kind == "normalized"
    turn, _ = game.resolve_action(hero, result.action_text, None)
    _assert_events_stay_english(turn.events)


@pytest.mark.asyncio
async def test_en_whispering_cellar_force_panel_no_czech_player_message():
    game = GameEngine()
    hero = game.create_character(1, "EnForce", "human", "fighter")
    hero.location = "The Whispering Cellar"
    hero.quest_flags["cellar_panel_marked"] = True
    hero.abilities["strength"] = 20

    result = await interpret_player_text(
        "I push the panel with all my weight.",
        hero,
        narration_tier="lite",
        settings=get_settings(),
        language="en",
    )
    assert result.kind == "normalized"
    assert result.proposal and result.proposal.approach == "force"
    assert _CZECH_DIACRITICS.search(result.player_message or "") is None


@pytest.mark.asyncio
async def test_en_market_stall_inspect_open_intent_no_czech_in_engine_events():
    game = GameEngine()
    hero = game.create_character(1, "EnMarket", "elf", "rogue")
    hero.location = "The Goblin Market"

    result = await interpret_player_text(
        "I'll inspect Nib's stall carefully.",
        hero,
        narration_tier="lite",
        settings=get_settings(),
        language="en",
    )
    assert result.kind == "normalized"
    turn, _ = game.resolve_action(hero, result.action_text, None)
    _assert_events_stay_english(turn.events)