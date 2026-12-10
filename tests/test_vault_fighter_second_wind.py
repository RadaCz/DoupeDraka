"""Fighter Second Wind after vault falling stones — class option across explore mode."""

from __future__ import annotations

from app.db import decode_character_state, encode_character_state
from app.director.scene_package import build_scene_package
from app.engine.combat_effects import VAULT_HAZARD_FLAG
from app.engine.equipment import load_character_state
from app.engine.models import RollResult
from app.engine.service import GameEngine
from dataclasses import asdict


def _fighter_in_vault():
    game = GameEngine()
    hero = game.create_character(1, "Wind", "human", "fighter")
    hero.location = "The Vault of Echoes"
    hero.quest_flags["vault_unlocked"] = True
    assert hero.second_wind_available is True
    return game, hero


def test_falling_stones_open_second_wind_chip_then_heal_and_reload(monkeypatch):
    game, hero = _fighter_in_vault()

    def fail_dex(self, character, request):
        from app.engine.saving_throws import SavingThrowResult

        return SavingThrowResult(
            ability=request.ability,
            dc=request.dc,
            d20_roll=3,
            second_d20=None,
            ability_modifier=2,
            proficiency_bonus=0,
            proficient=False,
            total=5,
            modifier=2,
            success=False,
            advantage=False,
            disadvantage=False,
            source=request.source,
            source_id=request.source_id or "",
            lucky_note="",
            natural_1=False,
            natural_20=False,
        )

    monkeypatch.setattr(GameEngine, "resolve_saving_throw", fail_dex)
    monkeypatch.setattr(
        GameEngine,
        "roll",
        lambda self, expr, bonus=0: RollResult(expr, (4,), bonus, 4 + bonus),
    )

    before = hero.hp
    result, _ = game.resolve_action(hero, "explore the vault", None)
    assert result.state_changed
    assert hero.quest_flags.get(VAULT_HAZARD_FLAG)
    assert hero.hp < before

    pkg = build_scene_package(hero)
    assert pkg is not None
    ix_ids = {row["interaction_id"] for row in pkg["interactions"]}
    assert "vault.second_wind" in ix_ids
    assert any("Second Wind" in fact for fact in pkg["description_facts"])

    wounded = hero.hp
    heal, _ = game.resolve_action(hero, "second wind", None)
    assert heal.state_changed
    assert hero.hp > wounded
    assert hero.second_wind_available is False
    assert any("Second Wind" in line for line in heal.events)

    pkg2 = build_scene_package(hero)
    assert "vault.second_wind" not in {row["interaction_id"] for row in pkg2["interactions"]}

    payload = encode_character_state(asdict(hero))
    restored = load_character_state(decode_character_state(payload))
    assert restored.second_wind_available is False
    assert restored.quest_flags.get(VAULT_HAZARD_FLAG)
    assert restored.hp == hero.hp


def test_wizard_after_hazard_has_no_second_wind_chip(monkeypatch):
    game = GameEngine()
    hero = game.create_character(1, "Spark", "human", "wizard")
    hero.location = "The Vault of Echoes"
    hero.quest_flags["vault_unlocked"] = True
    hero.quest_flags[VAULT_HAZARD_FLAG] = True
    hero.hp = max(1, hero.max_hp - 4)

    pkg = build_scene_package(hero)
    assert "vault.second_wind" not in {row["interaction_id"] for row in pkg["interactions"]}
