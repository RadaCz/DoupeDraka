"""Rogue thieves' tools matter beyond the cellar — market runner-cache search."""

from __future__ import annotations

from dataclasses import asdict

from app.db import decode_character_state, encode_character_state
from app.engine.bandit_moral_aftermath import (
    FLAG_RUNNER_CACHE_FOUND,
    PACKING_SLIP_ITEM,
    RUNNER_CACHE_INVESTIGATION_DC,
)
from app.engine.equipment import load_character_state
from app.engine.models import RollResult
from app.engine.service import GameEngine


def _rogue_at_market_cache():
    game = GameEngine()
    hero = game.create_character(1, "Pick", "human", "rogue")
    hero.location = "The Goblin Market"
    hero.quest_flags["mc_helped_bandit"] = True
    hero.hp = max(hero.hp, 8)
    # Ensure tools (Rogue usually starts with them).
    if not any("thieves" in i.casefold() and "tool" in i.casefold() for i in hero.inventory):
        hero.inventory.append("Thieves' tools")
    return game, hero


def test_thieves_tools_lower_runner_cache_dc_and_skip_snag(monkeypatch):
    game, hero = _rogue_at_market_cache()
    hp_before = hero.hp
    seen: list[int] = []

    def fake(self, character, skill, dc, **kwargs):
        seen.append(dc)
        return RollResult("1d20", (3,), 2, 5), False, ""

    monkeypatch.setattr(GameEngine, "skill_check", fake)
    result, _ = game.resolve_action(hero, "search the loose fence board behind Nib's stall", None)
    assert result.state_changed
    assert seen == [RUNNER_CACHE_INVESTIGATION_DC - 2]
    assert hero.quest_flags.get(FLAG_RUNNER_CACHE_FOUND)
    assert PACKING_SLIP_ITEM in hero.inventory
    assert hero.hp == hp_before
    assert "thieves' tools" in result.events[0].casefold()
    assert "nail" not in " ".join(result.events).casefold() or "picks keep" in " ".join(
        result.events
    ).casefold()

    payload = encode_character_state(asdict(hero))
    restored = load_character_state(decode_character_state(payload))
    assert restored.quest_flags.get(FLAG_RUNNER_CACHE_FOUND)
    assert PACKING_SLIP_ITEM in restored.inventory


def test_without_tools_miss_can_snag(monkeypatch):
    game = GameEngine()
    hero = game.create_character(1, "Brawler", "human", "fighter")
    hero.location = "The Goblin Market"
    hero.quest_flags["mc_helped_bandit"] = True
    hero.hp = 10
    hero.inventory = [i for i in hero.inventory if not ("thieves" in i.casefold() and "tool" in i.casefold())]

    def fake(self, character, skill, dc, **kwargs):
        return RollResult("1d20", (2,), 1, 3), False, ""

    monkeypatch.setattr(GameEngine, "skill_check", fake)
    result, _ = game.resolve_action(hero, "search the loose fence board behind Nib's stall", None)
    assert result.state_changed
    assert hero.hp == 9
    assert "nail" in " ".join(result.events).casefold()
