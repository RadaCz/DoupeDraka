"""G-01 — Halfling Lucky re-applies advantage/disadvantage after rerolling a 1."""

from __future__ import annotations

import random

from app.engine.models import CharacterState
from app.engine.saving_throws import SavingThrowRequest, perform_saving_throw
from app.engine.service import GameEngine


def test_lucky_with_disadvantage_rerolls_one_then_keeps_lower_die():
    game = GameEngine(random.Random(1))
    hero = CharacterState(
        id="h1",
        owner_id=1,
        name="Pip",
        race="halfling",
        character_class="rogue",
        abilities={"strength": 10, "dexterity": 14, "constitution": 10, "intelligence": 10, "wisdom": 10, "charisma": 10},
    )
    rolls = iter([1, 10, 15])  # first die 1 → reroll 15; second die 10; disadv → min(15,10)=10

    def pull():
        return next(rolls)

    result = perform_saving_throw(
        game,
        hero,
        SavingThrowRequest(ability="dexterity", dc=5, source="test", source_id="t1", disadvantage=True),
        roll_d20=pull,
    )
    assert result.d20_roll == 10
    assert "Lucky" in (result.lucky_note or "")
