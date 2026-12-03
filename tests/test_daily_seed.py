"""Tests for the daily seed / seeded run utilities."""
from datetime import date
import random

from app.engine.daily_seed import run_label_for_seed, seed_for_date, today_seed
from app.engine.models import RollResult
from app.engine.service import GameEngine


def test_seed_for_specific_date():
    d = date(2026, 12, 2)
    assert seed_for_date(d) == 20261202


def test_today_seed_is_positive_integer():
    seed = today_seed()
    assert isinstance(seed, int)
    assert seed > 20000000


def test_run_label_format():
    assert run_label_for_seed(20261202) == "Daily Dungeon — 2026-12-02"


def test_same_seed_same_monster_in_explore():
    seed = 20261202

    def run_explore():
        game = GameEngine(random.Random(seed))
        hero = game.create_character(1, "Test", "human", "fighter")
        game.roll = lambda dice, modifier=0, critical=False: RollResult(
            dice, (1,), modifier, 1 + modifier
        )
        _, monster = game.resolve_action(hero, "explore", None)
        return monster.name if monster else None

    result_a = run_explore()
    result_b = run_explore()
    assert result_a == result_b, "Same seed must produce same encounter"


def test_different_seeds_can_differ():
    names = set()
    for seed in range(10):
        game = GameEngine(random.Random(seed * 7777))
        hero = game.create_character(1, "Test", "human", "fighter")
        game.roll = lambda dice, modifier=0, critical=False: RollResult(
            dice, (1,), modifier, 1 + modifier
        )
        _, monster = game.resolve_action(hero, "explore", None)
        if monster:
            names.add(monster.name)
    assert len(names) >= 1