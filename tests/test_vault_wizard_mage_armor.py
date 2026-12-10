"""Wizard Mage Armor after vault falling stones — class risk mitigation across explore mode."""

from __future__ import annotations

from dataclasses import asdict

from app.db import decode_character_state, encode_character_state
from app.director.scene_package import build_scene_package
from app.engine.combat_effects import VAULT_HAZARD_FLAG
from app.engine.equipment import load_character_state
from app.engine.models import RollResult
from app.engine.service import GameEngine


def _wizard_in_vault():
    game = GameEngine()
    hero = game.create_character(1, "Arc", "human", "wizard")
    hero.location = "The Vault of Echoes"
    hero.quest_flags["vault_unlocked"] = True
    assert any((s or "").casefold() == "mage armor" for s in (*(hero.known_spells or []), *(hero.prepared_spells or [])))
    assert int((hero.spell_slots or {}).get(1, 0) or 0) > 0
    assert not hero.mage_armor_active
    return game, hero


def test_falling_stones_open_mage_armor_chip_then_ac_and_reload(monkeypatch):
    game, hero = _wizard_in_vault()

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

    ac_before = hero.armor_class
    slots_before = int((hero.spell_slots or {}).get(1, 0) or 0)
    result, _ = game.resolve_action(hero, "explore the vault", None)
    assert result.state_changed
    assert hero.quest_flags.get(VAULT_HAZARD_FLAG)

    pkg = build_scene_package(hero)
    assert pkg is not None
    ix_ids = {row["interaction_id"] for row in pkg["interactions"]}
    assert "vault.mage_armor" in ix_ids
    assert "vault.second_wind" not in ix_ids
    assert "vault.cure_wounds" not in ix_ids
    assert any("Mage Armor" in fact for fact in pkg["description_facts"])

    cast, _ = game.resolve_action(hero, "cast Mage Armor", None)
    assert cast.state_changed
    assert hero.mage_armor_active is True
    assert hero.armor_class > ac_before
    assert int((hero.spell_slots or {}).get(1, 0) or 0) == slots_before - 1
    assert any("Mage Armor" in line for line in cast.events)

    pkg2 = build_scene_package(hero)
    assert "vault.mage_armor" not in {row["interaction_id"] for row in pkg2["interactions"]}

    payload = encode_character_state(asdict(hero))
    restored = load_character_state(decode_character_state(payload))
    assert restored.quest_flags.get(VAULT_HAZARD_FLAG)
    assert restored.mage_armor_active is True
    assert restored.armor_class == hero.armor_class

    def slot1(slots: dict | None) -> int:
        if not slots:
            return 0
        return int(slots.get(1, slots.get("1", 0)) or 0)

    assert slot1(restored.spell_slots) == slot1(hero.spell_slots)


def test_rogue_after_hazard_has_no_mage_armor_chip():
    game = GameEngine()
    hero = game.create_character(1, "Sly", "human", "rogue")
    hero.location = "The Vault of Echoes"
    hero.quest_flags["vault_unlocked"] = True
    hero.quest_flags[VAULT_HAZARD_FLAG] = True
    hero.hp = max(1, hero.max_hp - 4)

    pkg = build_scene_package(hero)
    assert "vault.mage_armor" not in {row["interaction_id"] for row in pkg["interactions"]}
