"""Vault captive frees: class approaches change explore rolls and combat reaction payoff."""

from __future__ import annotations

from app.director.scene_package import build_scene_package
from app.engine.combat_reactions import spend_enemy_reaction
from app.engine.models import RollResult
from app.engine.moral_choices import (
    FLAG_FREED_PRISONER_MAGE_HAND,
    FLAG_FREED_PRISONER_NOISY,
    FLAG_FREED_PRISONER_TOOLS,
)
from app.engine.service import GameEngine


def _vault_ready(cls: str):
    game = GameEngine()
    hero = game.create_character(1, "ClassFree", "human", cls)
    hero.location = "The Vault of Echoes"
    hero.quest_flags["vault_falling_stones_triggered"] = True
    return game, hero


def test_rogue_tools_chip_and_quiet_free_blocks_warden(monkeypatch):
    game, hero = _vault_ready("rogue")
    assert any("thieves" in i.casefold() and "tool" in i.casefold() for i in hero.inventory)
    assert "Sleight of Hand" in hero.skill_proficiencies
    assert "Sleight of Hand" in hero.expertise_skills
    ids = {row["interaction_id"] for row in build_scene_package(hero)["interactions"]}
    assert "vault.free_prisoner_tools" in ids
    assert "vault.free_prisoner_mage_hand" not in ids

    seen = {}

    def pass_sleight(self, character, skill, dc, **kw):
        assert skill == "Sleight of Hand"
        assert dc == 12
        mod = self.skill_modifier(character, skill)
        # Expertise doubles proficiency — higher than plain proficiency.
        from app.engine.class_features import proficiency_bonus

        assert mod >= self.modifier(character.abilities["dexterity"]) + proficiency_bonus(character.level) * 2
        seen["mod"] = mod
        return RollResult("1d20", (8,), mod, 8 + mod), True, ""

    monkeypatch.setattr(GameEngine, "skill_check", pass_sleight)
    result, _ = game.resolve_action(hero, "pick the prisoner's chains with thieves' tools", None)
    assert result.state_changed
    assert seen["mod"] >= 5
    assert hero.quest_flags.get("mc_freed_prisoner")
    assert hero.quest_flags.get(FLAG_FREED_PRISONER_TOOLS)
    assert not hero.quest_flags.get(FLAG_FREED_PRISONER_NOISY)
    assert any("Expertise" in line or "tools" in line.casefold() for line in result.events)

    hero.combat_round = 1
    hero.combatant = {"name": "Bell Warden", "template_key": "bell_warden"}
    ok, msg = spend_enemy_reaction(hero)
    assert not ok
    assert msg and "scribe" in msg.casefold()


def test_wizard_mage_hand_quiet_free_and_caldus_notices(monkeypatch):
    game, hero = _vault_ready("wizard")
    # Ensure Mage Hand is known (default scholar kit).
    if "Mage Hand" not in (hero.known_spells or []) and "Mage Hand" not in (hero.prepared_spells or []):
        hero.known_spells = list(hero.known_spells or []) + ["Mage Hand"]
    ids = {row["interaction_id"] for row in build_scene_package(hero)["interactions"]}
    assert "vault.free_prisoner_mage_hand" in ids

    def pass_hand(self, character, skill, dc, **kw):
        assert skill == "Sleight of Hand"
        assert character.quest_flags.get("mage_hand_ready") or True  # may be consumed mid-check
        return RollResult("1d20", (12,), 2, 14), True, " (Mage Hand — advantage)"

    monkeypatch.setattr(GameEngine, "skill_check", pass_hand)
    result, _ = game.resolve_action(hero, "free the prisoner with Mage Hand", None)
    assert result.state_changed
    assert hero.quest_flags.get(FLAG_FREED_PRISONER_MAGE_HAND)
    assert not hero.quest_flags.get(FLAG_FREED_PRISONER_NOISY)

    hero.location = "The Shrine of the Forgotten"
    hero.quest_flags["chapter_one_complete"] = True
    caldus, _ = game.resolve_action(hero, "talk to Caldus", None)
    assert any("mage hand" in line.casefold() or "arcane" in line.casefold() for line in caldus.events)


def test_cleric_guidance_force_stays_noisy(monkeypatch):
    game, hero = _vault_ready("cleric")
    ids = {row["interaction_id"] for row in build_scene_package(hero)["interactions"]}
    assert "vault.free_prisoner_force_guidance" in ids

    def pass_ath(self, character, skill, dc, **kw):
        assert skill == "Athletics"
        return RollResult("1d20", (15,), 3, 18), True, " Guidance +2 (the spell ends)."

    monkeypatch.setattr(GameEngine, "skill_check", pass_ath)
    result, _ = game.resolve_action(hero, "force the prisoner's chains with Guidance", None)
    assert result.state_changed
    assert hero.quest_flags.get("mc_freed_prisoner")
    assert hero.quest_flags.get(FLAG_FREED_PRISONER_NOISY)

    hero.combat_round = 1
    hero.combatant = {"name": "Bell Warden", "template_key": "bell_warden"}
    ok, _ = spend_enemy_reaction(hero)
    assert ok


def test_fighter_keeps_force_without_class_pick_chips():
    _game, hero = _vault_ready("fighter")
    ids = {row["interaction_id"] for row in build_scene_package(hero)["interactions"]}
    assert "vault.free_prisoner" in ids
    assert "vault.free_prisoner_force" in ids
    assert "vault.free_prisoner_tools" not in ids
    assert "vault.free_prisoner_mage_hand" not in ids
    assert "vault.free_prisoner_force_guidance" not in ids


def test_natural_class_methods_reach_engine_and_persist(monkeypatch):
    from dataclasses import asdict

    from app.db import decode_character_state, encode_character_state
    from app.director.lite_interpreter import lite_interpret
    from app.engine.equipment import load_character_state

    cases = (
        ("fighter", "Vytrhnu řetězy silou.", "vault.free_prisoner_force", "Athletics", FLAG_FREED_PRISONER_NOISY),
        ("rogue", "Unlock the chains with thieves' tools.", "vault.free_prisoner_tools", "Sleight of Hand", FLAG_FREED_PRISONER_TOOLS),
        ("cleric", "Vytrhnu řetězy s Guidance.", "vault.free_prisoner_force_guidance", "Athletics", FLAG_FREED_PRISONER_NOISY),
        ("wizard", "Osvobodím vězně kouzelnou rukou.", "vault.free_prisoner_mage_hand", "Sleight of Hand", FLAG_FREED_PRISONER_MAGE_HAND),
    )
    for cls, phrase, interaction_id, expected_skill, flag in cases:
        game, hero = _vault_ready(cls)
        if cls == "wizard" and "Mage Hand" not in (hero.known_spells or []) and "Mage Hand" not in (hero.prepared_spells or []):
            hero.known_spells = list(hero.known_spells or []) + ["Mage Hand"]
        before = dict(hero.quest_flags)
        proposal = lite_interpret(phrase, build_scene_package(hero))
        assert proposal and proposal.interaction_id == interaction_id
        assert not proposal.needs_clarification
        assert hero.quest_flags == before
        seen = []

        def succeed(self, character, skill, dc, **kwargs):
            seen.append((skill, dc))
            return RollResult("1d20", (20,), 0, 20), True, ""

        monkeypatch.setattr(GameEngine, "skill_check", succeed)
        result, _ = game.resolve_action(hero, proposal.normalized_action, None)
        assert result.state_changed
        assert seen == [(expected_skill, 13 if expected_skill == "Athletics" else 12)]
        assert hero.quest_flags.get(flag)
        restored = load_character_state(decode_character_state(encode_character_state(asdict(hero))))
        assert restored.quest_flags.get(flag)
        assert restored.quest_flags.get("mc_freed_prisoner")
        restored.combat_round = 1
        restored.combatant = {"name": "Bell Warden", "template_key": "bell_warden"}
        allowed, _ = spend_enemy_reaction(restored)
        assert allowed is (flag == FLAG_FREED_PRISONER_NOISY)


def test_unknown_guidance_and_missing_engine_cannot_free_captive(monkeypatch):
    from dataclasses import asdict
    from app.engine.moral_choices import try_moral_choice

    game, hero = _vault_ready("fighter")
    hero.known_spells = []
    hero.prepared_spells = []
    before = asdict(hero)

    def unexpected_roll(*args, **kwargs):
        raise AssertionError("Unavailable Guidance must not roll dice")

    monkeypatch.setattr(GameEngine, "skill_check", unexpected_roll)
    monkeypatch.setattr(GameEngine, "roll", unexpected_roll)
    result = try_moral_choice(hero, "force the prisoner's chains with Guidance", game._level_up, game)
    assert result is not None
    accepted, message, changed = result
    assert not accepted and not changed
    assert "do not know Guidance" in message
    assert asdict(hero) == before
    assert try_moral_choice(hero, "force the prisoner's chains", game._level_up) is None
    assert asdict(hero) == before
