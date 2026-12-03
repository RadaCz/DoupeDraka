"""Combat text batch 2 — engine keeps EN facts; API still returns denial lines."""

from __future__ import annotations

import random

import pytest

from app.engine.combat_spell_range import format_spell_range_denial_en
from app.engine.service import GameEngine
from tests.test_spells import create_hero


@pytest.fixture
def game() -> GameEngine:
    return GameEngine(random.Random(41))


def test_cast_fire_bolt_beyond_range_events_stay_english(game: GameEngine):
    """Text input path: engine stores canonical EN denial (CS is frontend presentation)."""
    hero = create_hero("wizard", intelligence=16)
    hero.in_combat = True
    hero.combat_turn = "player"
    hero.combat_distance_ft = 121
    hero.combatant = {"name": "Goblin scout"}
    hero.known_spells = ["Fire Bolt"]
    hero.prepared_spells = ["Fire Bolt"]
    hero.spell_slots = {1: 2}
    from app.engine.models import MonsterState

    monster = MonsterState(name="Goblin scout", hp=12, max_hp=12, armor_class=13)
    result, _ = game.resolve_action(hero, "cast Fire Bolt", monster)
    assert result.action_rejected
    joined = " ".join(result.events)
    assert joined == format_spell_range_denial_en("Fire Bolt", 120, 121)
    assert "ft away" in joined