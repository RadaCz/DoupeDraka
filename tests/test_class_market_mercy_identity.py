"""Fighter / Rogue / Cleric multi-situation identity on Market mercy aftermath.

Explore (fence board) + social (slip press) change costs/outcomes via existing resolvers.
"""

from __future__ import annotations

from dataclasses import asdict

from app.db import decode_character_state, encode_character_state
from app.director.scene_package import build_scene_package
from app.engine.bandit_moral_aftermath import (
    FLAG_RUNNER_CACHE_FOUND,
    FLAG_SLIP_PRESSED,
    PACKING_SLIP_ITEM,
    RUNNER_CACHE_INVESTIGATION_DC,
    RUNNER_CACHE_TOOLS_DC,
    SLIP_INTIMIDATION_BONUS_GP,
    preferred_runner_cache_action,
    preferred_slip_press_action,
)
from app.engine.economy_balance import BANDIT_OWED_POTION_SURCHARGE_GP, HEALING_POTION_PRICE_GP, healing_potion_price_gp
from app.engine.equipment import load_character_state
from app.engine.models import RollResult
from app.engine.service import GameEngine


def _hero(klass: str):
    game = GameEngine()
    hero = game.create_character(1, "ClassCut", "human", klass)
    hero.location = "The Goblin Market"
    hero.quest_flags["mc_helped_bandit"] = True
    hero.quest_flags["mc_bandit_owed"] = True
    hero.hp = max(hero.hp, 10)
    return game, hero


def test_fighter_force_cache_then_intimidate_clears_surcharge_and_reloads(monkeypatch):
    game, hero = _hero("fighter")
    hero.inventory = [i for i in hero.inventory if not ("thieves" in i.casefold() and "tool" in i.casefold())]
    assert "force" in preferred_runner_cache_action(hero).casefold()
    assert "intimidate" in preferred_slip_press_action(hero).casefold()

    pkg = build_scene_package(hero)
    chip = next(i for i in pkg["interactions"] if i["interaction_id"] == "market.search_runner_cache")
    assert "force" in chip["suggested_action_text"].casefold()

    seen: list[tuple[str, int]] = []

    def fake(self, character, skill, dc, **kwargs):
        seen.append((skill, dc))
        return RollResult("1d20", (18,), 2, 20), True, ""

    monkeypatch.setattr(GameEngine, "skill_check", fake)
    cache, _ = game.resolve_action(hero, preferred_runner_cache_action(hero), None)
    assert cache.state_changed
    assert seen == [("Athletics", RUNNER_CACHE_INVESTIGATION_DC)]
    assert hero.quest_flags.get(FLAG_RUNNER_CACHE_FOUND)
    assert any("fighter" in line.casefold() for line in cache.events)

    gold_before = hero.gold
    price_before = healing_potion_price_gp(hero.quest_flags)
    assert price_before == HEALING_POTION_PRICE_GP + BANDIT_OWED_POTION_SURCHARGE_GP

    press, _ = game.resolve_action(hero, preferred_slip_press_action(hero), None)
    assert press.state_changed
    assert hero.quest_flags.get(FLAG_SLIP_PRESSED)
    assert not hero.quest_flags.get("mc_bandit_owed")
    assert hero.gold == gold_before + SLIP_INTIMIDATION_BONUS_GP
    assert healing_potion_price_gp(hero.quest_flags) == HEALING_POTION_PRICE_GP
    assert any("surcharge" in line.casefold() for line in press.events)

    payload = encode_character_state(asdict(hero))
    restored = load_character_state(decode_character_state(payload))
    assert restored.quest_flags.get(FLAG_SLIP_PRESSED)
    assert not restored.quest_flags.get("mc_bandit_owed")
    assert healing_potion_price_gp(restored.quest_flags) == HEALING_POTION_PRICE_GP


def test_rogue_tools_cache_and_bluff_clears_surcharge(monkeypatch):
    game, hero = _hero("rogue")
    if not any("thieves" in i.casefold() and "tool" in i.casefold() for i in hero.inventory):
        hero.inventory.append("Thieves' tools")
    assert "thieves" in preferred_runner_cache_action(hero).casefold()

    def fake(self, character, skill, dc, **kwargs):
        assert skill == "Investigation"
        assert dc == RUNNER_CACHE_TOOLS_DC
        return RollResult("1d20", (4,), 2, 6), False, ""

    monkeypatch.setattr(GameEngine, "skill_check", fake)
    hp_before = hero.hp
    cache, _ = game.resolve_action(hero, preferred_runner_cache_action(hero), None)
    assert cache.state_changed
    assert hero.hp == hp_before
    assert PACKING_SLIP_ITEM in hero.inventory

    press, _ = game.resolve_action(hero, preferred_slip_press_action(hero), None)
    assert press.state_changed
    assert not hero.quest_flags.get("mc_bandit_owed")
    assert any("bluff" in line.casefold() or "rogue" in line.casefold() for line in press.events)


def test_cleric_guidance_cache_and_persuade_clears_surcharge(monkeypatch):
    game, hero = _hero("cleric")
    hero.inventory = [i for i in hero.inventory if not ("thieves" in i.casefold() and "tool" in i.casefold())]
    if "Guidance" not in (hero.known_spells or []) and "Guidance" not in (hero.prepared_spells or []):
        hero.prepared_spells = list(hero.prepared_spells or []) + ["Guidance"]
    assert "guidance" in preferred_runner_cache_action(hero).casefold()
    assert "persuade" in preferred_slip_press_action(hero).casefold()

    def fake(self, character, skill, dc, **kwargs):
        assert skill == "Investigation"
        return RollResult("1d20", (12,), 2, 14), True, ""

    monkeypatch.setattr(GameEngine, "skill_check", fake)
    cache, _ = game.resolve_action(hero, preferred_runner_cache_action(hero), None)
    assert cache.state_changed
    assert any("guidance" in line.casefold() for line in cache.events)
    assert hero.quest_flags.get(FLAG_RUNNER_CACHE_FOUND)

    press, _ = game.resolve_action(hero, preferred_slip_press_action(hero), None)
    assert press.state_changed
    assert not hero.quest_flags.get("mc_bandit_owed")
    assert any("persuasion" in line.casefold() or "cleric" in line.casefold() for line in press.events)


def test_plain_show_leaves_mercy_surcharge():
    game, hero = _hero("wizard")
    hero.quest_flags[FLAG_RUNNER_CACHE_FOUND] = True
    hero.inventory.append(PACKING_SLIP_ITEM)
    price_before = healing_potion_price_gp(hero.quest_flags)
    press, _ = game.resolve_action(hero, "show Nib the packing slip", None)
    assert press.state_changed
    assert hero.quest_flags.get("mc_bandit_owed")
    assert healing_potion_price_gp(hero.quest_flags) == price_before
