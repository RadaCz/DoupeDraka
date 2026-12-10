"""Rogue Hit Die short rest after vault falling stones — class recovery across explore mode."""

from __future__ import annotations

from dataclasses import asdict

from app.db import decode_character_state, encode_character_state
from app.director.scene_package import build_scene_package
from app.engine.class_hit_dice import hit_dice_remaining
from app.engine.combat_effects import VAULT_HAZARD_FLAG
from app.engine.equipment import load_character_state
from app.engine.models import RollResult
from app.engine.service import GameEngine


def _rogue_in_vault():
    game = GameEngine()
    hero = game.create_character(1, "Sly", "human", "rogue")
    hero.location = "The Vault of Echoes"
    hero.quest_flags["vault_unlocked"] = True
    assert hit_dice_remaining(hero) > 0
    return game, hero


def test_falling_stones_open_rogue_short_rest_chip_then_heal_and_reload(monkeypatch):
    game, hero = _rogue_in_vault()

    def fail_dex(self, character, request):
        from app.engine.saving_throws import SavingThrowResult

        return SavingThrowResult(
            ability=request.ability,
            dc=request.dc,
            d20_roll=3,
            second_d20=None,
            ability_modifier=3,
            proficiency_bonus=0,
            proficient=False,
            total=6,
            modifier=3,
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
        lambda self, expr, bonus=0: RollResult(expr, (5,), bonus, 5 + bonus),
    )

    before = hero.hp
    result, _ = game.resolve_action(hero, "explore the vault", None)
    assert result.state_changed
    assert hero.quest_flags.get(VAULT_HAZARD_FLAG)
    assert hero.hp < before

    pkg = build_scene_package(hero)
    assert pkg is not None
    ix_ids = {row["interaction_id"] for row in pkg["interactions"]}
    assert "vault.rogue_short_rest" in ix_ids
    assert "rest.short" not in ix_ids
    assert "vault.second_wind" not in ix_ids
    assert "vault.mage_armor" not in ix_ids
    assert any("Hit Die" in fact or "short rest" in fact.casefold() for fact in pkg["description_facts"])

    wounded = hero.hp
    rest, _ = game.resolve_action(hero, "take a short rest", None)
    assert rest.state_changed
    assert hero.hp > wounded
    assert hit_dice_remaining(hero) == 0
    assert any("short rest" in line.casefold() or "Hit Die" in line for line in rest.events)

    pkg2 = build_scene_package(hero)
    assert "vault.rogue_short_rest" not in {row["interaction_id"] for row in pkg2["interactions"]}

    payload = encode_character_state(asdict(hero))
    restored = load_character_state(decode_character_state(payload))
    assert restored.quest_flags.get(VAULT_HAZARD_FLAG)
    assert restored.hp == hero.hp
    assert hit_dice_remaining(restored) == 0


def test_fighter_after_hazard_keeps_generic_short_rest_not_rogue_chip():
    game = GameEngine()
    hero = game.create_character(1, "Steel", "human", "fighter")
    hero.location = "The Vault of Echoes"
    hero.quest_flags["vault_unlocked"] = True
    hero.quest_flags[VAULT_HAZARD_FLAG] = True
    hero.hp = max(1, hero.max_hp - 4)
    # Spent Second Wind so recovery falls through to short rest.
    hero.second_wind_available = False

    pkg = build_scene_package(hero)
    ix_ids = {row["interaction_id"] for row in pkg["interactions"]}
    assert "vault.rogue_short_rest" not in ix_ids
    assert "rest.short" in ix_ids
