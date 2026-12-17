"""Story combat opens must roll DEX initiative — no player-first bypass."""

from __future__ import annotations

import random

from app.engine.models import RollResult
from app.engine.service import GameEngine


def _force_player_wins_init(game: GameEngine) -> None:
    pool = [20, 1]

    def fake_roll(dice: str, modifier: int = 0, critical: bool = False):
        n = pool.pop(0) if pool else 10
        return RollResult(dice=dice, values=(n,), modifier=modifier, total=n + modifier)

    game.roll = fake_roll


def test_green_hand_toll_fight_rolls_initiative():
    game = GameEngine(random.Random(1))
    hero = game.create_character(1, "Toll", "human", "fighter")
    hero.level = 3
    hero.location = "The Moonbroken Landing"
    hero.quest_flags = {
        "green_hand_quest_accepted": True,
        "caldus_warden_victory_reported": True,
    }
    _force_player_wins_init(game)
    result, monster = game.resolve_action(hero, "cut the toll rope", None)
    assert monster is not None
    assert hero.in_combat
    assert any("Initiative:" in line for line in result.events)
    assert "The creature has not attacked yet" not in " ".join(result.events)


def test_crypt_shadow_failure_rolls_initiative():
    game = GameEngine(random.Random(2))
    hero = game.create_character(1, "Relic", "human", "fighter")
    hero.location = "The Forgotten Crypt"
    game.resolve_action(hero, "inspect the cracked sarcophagus", None)
    _force_player_wins_init(game)

    def fail_check(character, skill, dc):
        return RollResult(dice="1d20", values=(2,), modifier=0, total=2), False, ""

    game.skill_check = fail_check
    result, monster = game.resolve_action(hero, "investigate the relic", None)
    assert monster is not None
    assert hero.in_combat
    assert any("Initiative:" in line for line in result.events)
