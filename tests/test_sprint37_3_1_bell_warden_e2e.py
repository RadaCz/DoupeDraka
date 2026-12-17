"""Sprint 37.3.1 — Bell Warden defeat, chapter flag, and post-defeat state.

Engine combat simulation with fixture HP resets — not Mini App E2E.
UI coverage: frontend/e2e/bell-warden-ui.spec.ts.
"""

from __future__ import annotations

import random
from dataclasses import asdict

import pytest
from app.db import decode_character_state, encode_character_state
from app.engine.economy_balance import CHAPTER_BOSS_GOLD_GP
from app.engine.encounters import monster_template_key
from app.engine.models import MonsterState
from app.engine.service import GameEngine

from tests.combat_turn_helpers import (
    resolve_combat_action_for_simulation,
    resolve_pending_ability_choice_for_test,
)


def _pit_fighter(game: GameEngine, *, hp: int | None = None):
    hero = game.create_character(1, "Finale", "human", "fighter")
    hero.quest_flags = {"vault_unlocked": True}
    hero.location = "The Bell Warden's Pit"
    for _ in range(3):
        game._grant_xp(hero, 100)
    resolve_pending_ability_choice_for_test(game, hero)
    if hp is not None:
        hero.hp = hp
    return hero


def _turn(game: GameEngine, hero, action: str):
    monster = MonsterState(**hero.combatant) if hero.combatant else None
    result, active = resolve_combat_action_for_simulation(game, hero, action, monster)
    hero.combatant = asdict(active) if active else None
    return result


@pytest.mark.regress
def test_bell_warden_defeat_sets_chapter_one_complete_and_rewards():
    game = GameEngine(random.Random(22))
    hero = _pit_fighter(game)
    gold_before = hero.gold
    _turn(game, hero, "attack the Bell Warden")
    for _ in range(120):
        if hero.quest_flags.get("chapter_one_complete"):
            break
        if hero.hp <= 0:
            hero.location = "The Bell Warden's Pit"
            hero.hp = max(hero.max_hp // 2, 1)
            hero.in_combat = False
            hero.combatant = None
            _turn(game, hero, "attack the Bell Warden")
            continue
        if hero.in_combat and hero.combatant:
            name = MonsterState(**hero.combatant).name
            _turn(game, hero, f"attack {name}")
        else:
            _turn(game, hero, "attack the Bell Warden")

    assert hero.quest_flags.get("chapter_one_complete")
    assert hero.gold >= gold_before + CHAPTER_BOSS_GOLD_GP
    assert not hero.in_combat


@pytest.mark.regress
def test_chapter_one_complete_persists_through_encode_decode():
    game = GameEngine(random.Random(22))
    hero = _pit_fighter(game)
    game._chapter_one_boss_rewards(hero, "bell_warden")
    assert hero.quest_flags.get("chapter_one_complete")

    blob = encode_character_state(asdict(hero))
    restored = decode_character_state(blob)
    assert restored["quest_flags"].get("chapter_one_complete")
    assert restored["gold"] == hero.gold


@pytest.mark.regress
def test_low_hp_at_pit_still_opens_bell_warden_encounter():
    game = GameEngine(random.Random(3))
    hero = _pit_fighter(game, hp=1)
    assert hero.hp == 1
    result, _ = game.resolve_action(hero, "attack the Bell Warden", None)
    assert result.state_changed
    # Initiative-backed open: enemy may act first and drop a 1 HP hero before the turn returns.
    assert any("Initiative:" in line for line in result.events)
    assert any("Bell Warden" in line for line in result.events)
    if hero.in_combat and hero.combatant:
        assert monster_template_key(MonsterState(**hero.combatant)) == "bell_warden"
