"""Regression: UI-suggested verbs must not soft-fail as narrative_only (Lite interpret)."""

from __future__ import annotations

import asyncio
from typing import Any

import pytest

from app.director.interpret import interpret_player_text
from app.director.lite_interpreter import lite_interpret
from app.director.scene_package import build_scene_package
from app.engine.service import GameEngine
from app.settings import Settings

# Mirrors ActionComposer / CombatActionDeck / gameActions chips (EN canonical text).
UI_SUGGESTED_PHRASES: list[tuple[str, dict[str, Any], str]] = [
    ("The Whispering Cellar", {}, "search The Whispering Cellar"),
    ("The Whispering Cellar", {}, "take a short rest"),
    ("The Whispering Cellar", {"in_combat": True, "enemy": "Goblin scout"}, "attack Goblin scout"),
    ("The Whispering Cellar", {"in_combat": True, "enemy": "Goblin scout"}, "defend"),
    ("The Whispering Cellar", {"in_combat": True, "enemy": "Goblin scout"}, "flee"),
    ("The Whispering Cellar", {"in_combat": True, "enemy": "Goblin scout", "inventory": ["healing potion"]}, "use potion"),
    ("The Goblin Market", {"inventory": ["healing potion"]}, "buy healing potion"),
    ("The Goblin Market", {"inventory": ["healing potion"]}, "sell healing potion"),
    ("The Goblin Market", {"inventory": ["healing potion"]}, "drink my healing potion"),
    ("The Goblin Market", {"inventory": ["shortsword", "mace"]}, "wear mace"),
    (
        "The Shrine of the Forgotten",
        {},
        "talk to Caldus about the shrine bell",
    ),
    ("The Whispering Cellar", {}, "travel to The Sunken Corridor"),
]


def _hero(location: str, flags: dict[str, Any]):
    game = GameEngine()
    hero = game.create_character(1, "Chip", "human", "fighter")
    hero.location = location
    hero.quest_flags.update(flags.get("quest_flags") or {})
    if flags.get("inventory"):
        hero.inventory = list(flags["inventory"])
    if flags.get("in_combat"):
        hero.in_combat = True
        hero.combat_turn = "player"
        name = str(flags.get("enemy") or "Goblin")
        hero.combatant = type(
            "C",
            (),
            {"name": name, "hp": 6, "max_hp": 7, "armor_class": 13},
        )()
    return game, hero


@pytest.mark.parametrize("location,flags,phrase", UI_SUGGESTED_PHRASES)
def test_lite_interpret_ui_phrases_not_narrative_only(location, flags, phrase):
    _, hero = _hero(location, flags)
    pkg = build_scene_package(hero)
    assert pkg is not None
    proposal = lite_interpret(
        phrase,
        pkg,
        language="en",
        inventory=list(hero.inventory or []),
    )
    assert proposal is not None
    assert not proposal.narrative_only, f"{phrase!r} at {location} surfaced narrative_only"


@pytest.mark.parametrize("location,flags,phrase", UI_SUGGESTED_PHRASES)
def test_interpret_ui_phrases_not_narrative_kind(location, flags, phrase):
    async def run() -> str:
        _, hero = _hero(location, flags)
        settings = Settings()
        result = await interpret_player_text(
            phrase,
            hero,
            narration_tier="lite",
            settings=settings,
            language="en",
        )
        return result.kind

    kind = asyncio.run(run())
    assert kind != "narrative", f"{phrase!r} at {location} returned interpret kind={kind!r}"