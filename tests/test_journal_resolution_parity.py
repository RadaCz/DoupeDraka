"""ARCH-1.2 — resolution beats must not duplicate on API-style double-finalize."""

from __future__ import annotations

import random

import pytest

from app.engine.models import MonsterState
from app.engine.service import GameEngine

pytestmark = pytest.mark.regress


def test_finalize_clears_capture_buffer_so_second_pass_does_not_duplicate_beats():
    game = GameEngine(random.Random(7))
    hero = game.create_character(1, "Hero", "human", "fighter", None)
    hero.in_combat = True
    hero.combat_turn = "player"
    monster = MonsterState(
        name="Goblin",
        hp=12,
        max_hp=12,
        armor_class=13,
        attack_bonus=4,
        damage="1d6+2",
        reward_xp=50,
        template_key="goblin",
    )
    result, active = game.resolve_action(hero, "attack", monster)
    first_beats = list((result.resolution or {}).get("beats") or [])
    assert first_beats
    second = game._finalize_turn_result(result, character=hero, monster=active)
    second_beats = list((second.resolution or {}).get("beats") or [])
    assert len(second_beats) == len(first_beats)