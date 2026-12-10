"""Vault captive: quiet free keeps Warden reaction block; Athletics force frees noisily."""

from __future__ import annotations

import random
from dataclasses import asdict

from app.db import decode_character_state, encode_character_state
from app.director.scene_package import build_scene_package
from app.engine.combat_reactions import spend_enemy_reaction
from app.engine.models import CharacterState, RollResult
from app.engine.moral_choices import FLAG_FREED_PRISONER_NOISY, try_moral_choice
from app.engine.service import GameEngine


def _vault_ready(cls: str = "fighter"):
    game = GameEngine(random.Random(71))
    hero = game.create_character(1, "Hero", "human", cls)
    hero.location = "The Vault of Echoes"
    # Captive chips require the moral surface (hazard already engaged in play).
    hero.quest_flags["vault_falling_stones_triggered"] = True
    return game, hero


def test_quiet_free_still_blocks_warden_reaction_and_survives_reload():
    game, hero = _vault_ready("wizard")
    ids = {row["interaction_id"] for row in build_scene_package(hero)["ui_suggestions"]}
    assert "vault.free_prisoner" in ids
    assert "vault.free_prisoner_force" in ids

    result, _ = game.resolve_action(hero, "free the prisoner", None)
    assert result.state_changed
    assert hero.quest_flags.get("mc_freed_prisoner")
    assert not hero.quest_flags.get(FLAG_FREED_PRISONER_NOISY)

    hero.combat_round = 1
    hero.combatant = {"name": "Bell Warden", "template_key": "bell_warden"}
    ok, msg = spend_enemy_reaction(hero)
    assert not ok
    assert msg and "scribe" in msg.casefold()

    reloaded = CharacterState(**decode_character_state(encode_character_state(asdict(hero))))
    assert reloaded.quest_flags.get("mc_freed_prisoner")
    assert not reloaded.quest_flags.get(FLAG_FREED_PRISONER_NOISY)


def test_force_free_athletics_leaves_warden_reaction(monkeypatch):
    game, hero = _vault_ready("fighter")

    def always_pass(self, character, skill, dc, **kw):
        assert skill == "Athletics"
        assert dc == 13
        return RollResult("1d20", (16,), 5, 21), True, ""

    monkeypatch.setattr(GameEngine, "skill_check", always_pass)
    result, _ = game.resolve_action(hero, "force the prisoner's chains", None)
    assert result.state_changed
    assert hero.quest_flags.get("mc_freed_prisoner")
    assert hero.quest_flags.get(FLAG_FREED_PRISONER_NOISY)
    joined = " ".join(result.events).casefold()
    assert "athletics" in joined
    assert "reaction" in joined

    hero.combat_round = 1
    hero.combatant = {"name": "Bell Warden", "template_key": "bell_warden"}
    ok, _ = spend_enemy_reaction(hero)
    assert ok  # noisy free does not suppress the reaction


def test_force_free_failure_does_not_free(monkeypatch):
    game, hero = _vault_ready("fighter")

    def always_fail(self, character, skill, dc, **kw):
        return RollResult("1d20", (2,), 5, 7), False, ""

    monkeypatch.setattr(GameEngine, "skill_check", always_fail)
    result, _ = game.resolve_action(hero, "force the prisoner's chains", None)
    assert result.state_changed
    assert not hero.quest_flags.get("mc_freed_prisoner")
    assert not hero.quest_flags.get(FLAG_FREED_PRISONER_NOISY)


def test_try_moral_choice_without_engine_keeps_legacy_quiet_free():
    game = GameEngine()
    hero = game.create_character(1, "F", "human", "fighter")
    hero.location = "The Vault of Echoes"
    accepted, message, changed = try_moral_choice(hero, "break the chains")
    assert accepted and changed
    assert hero.quest_flags.get("mc_freed_prisoner")
    # No engine → legacy quiet path (reaction block intact).
    assert not hero.quest_flags.get(FLAG_FREED_PRISONER_NOISY)
    assert "reaction" in message.casefold()
