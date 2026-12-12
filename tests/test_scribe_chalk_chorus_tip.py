"""Freed scribe chalk → Bell Chorus prep (living NPC knowledge, not talk-only)."""

from __future__ import annotations

import random
from dataclasses import asdict

from app.campaign_facts import recall_campaign_facts
from app.db import decode_character_state, encode_character_state
from app.director.scene_package import build_scene_package
from app.engine.bell_warden_boss import BELL_CHORUS_DC, maybe_bell_warden_phase_transition
from app.engine.chapter_one_prep import (
    FLAG_SCRIBE_CHALK_UNREADABLE,
    FLAG_SCRIBE_CHORUS_TIP,
    FLAG_SCRIBE_CHORUS_TIP_SPENT,
    SCRIBE_CHALK_NOISY_DC,
    chorus_prep_active,
)
from app.engine.encounters import build_monster
from app.engine.equipment import load_character_state
from app.engine.models import RollResult
from app.engine.saving_throws import SavingThrowResult
from app.engine.service import GameEngine


def _vault_hero(*, noisy: bool = False):
    game = GameEngine(random.Random(41))
    hero = game.create_character(1, "Mercy", "human", "fighter")
    hero.location = "The Vault of Echoes"
    hero.quest_flags["vault_unlocked"] = True
    hero.quest_flags["mc_freed_prisoner"] = True
    if noisy:
        hero.quest_flags["mc_freed_prisoner_noisy"] = True
    return game, hero


def _mock_wis(dc: int, *, success: bool = True) -> SavingThrowResult:
    total = 20 if success else 5
    return SavingThrowResult(
        ability="wisdom",
        dc=dc,
        d20_roll=total,
        second_d20=None,
        ability_modifier=0,
        proficiency_bonus=2,
        proficient=False,
        total=total,
        modifier=0,
        success=success,
        advantage=False,
        disadvantage=False,
        source="monster ability",
        source_id="bell_warden_bell_chorus",
        lucky_note="",
        natural_1=False,
        natural_20=False,
    )


def test_quiet_free_study_chalk_grants_chorus_tip_and_reloads():
    game, hero = _vault_hero(noisy=False)
    pkg = build_scene_package(hero)
    assert "vault.study_scribe_chalk" in {i["interaction_id"] for i in pkg["interactions"]}

    result, _ = game.resolve_action(hero, "study the scribe's chalk notes", None)
    assert result.state_changed
    assert hero.quest_flags.get(FLAG_SCRIBE_CHORUS_TIP)
    assert chorus_prep_active(hero.quest_flags)
    assert any("Bell Chorus" in line for line in result.events)

    payload = encode_character_state(asdict(hero))
    restored = load_character_state(decode_character_state(payload))
    assert restored.quest_flags.get(FLAG_SCRIBE_CHORUS_TIP)
    assert chorus_prep_active(restored.quest_flags)
    facts = recall_campaign_facts(restored, location="The Vault of Echoes")
    assert any(f.get("fact_id") == "prep:vault:scribe_chalk_chorus" for f in facts)

    pkg2 = build_scene_package(restored)
    assert "vault.study_scribe_chalk" not in {i["interaction_id"] for i in pkg2["interactions"]}


def test_noisy_free_study_requires_investigation(monkeypatch):
    game, hero = _vault_hero(noisy=True)
    seen: list[int] = []

    def fake_check(self, character, skill, dc, **kwargs):
        seen.append(dc)
        return RollResult("1d20", (14,), 2, 16), True, ""

    monkeypatch.setattr(GameEngine, "skill_check", fake_check)
    result, _ = game.resolve_action(hero, "study the smeared scribe chalk", None)
    assert result.state_changed
    assert seen == [SCRIBE_CHALK_NOISY_DC]
    assert hero.quest_flags.get(FLAG_SCRIBE_CHORUS_TIP)


def test_noisy_free_study_fail_loses_tip(monkeypatch):
    game, hero = _vault_hero(noisy=True)

    def fake_check(self, character, skill, dc, **kwargs):
        return RollResult("1d20", (2,), 1, 3), False, ""

    monkeypatch.setattr(GameEngine, "skill_check", fake_check)
    result, _ = game.resolve_action(hero, "study the smeared scribe chalk", None)
    assert result.state_changed
    assert hero.quest_flags.get(FLAG_SCRIBE_CHALK_UNREADABLE)
    assert not hero.quest_flags.get(FLAG_SCRIBE_CHORUS_TIP)
    assert not chorus_prep_active(hero.quest_flags)

    again, _ = game.resolve_action(hero, "study the smeared scribe chalk", None)
    assert not again.state_changed


def test_bell_chorus_triggers_on_lethal_hit_below_half():
    """Killing blows must still run phase II — rogue sneak paths can delete the Warden in one swing."""
    from tests.combat_turn_helpers import resolve_combat_action_for_simulation

    game, hero = _vault_hero(noisy=False)
    for _ in range(3):
        game._grant_xp(hero, 100)
    hero.location = "The Bell Warden's Pit"
    monster = build_monster("normal", "bell_warden")
    monster.hp = 4
    hero.in_combat = True
    hero.combat_flags["hidden"] = True
    hero.combat_flags["attack_advantage"] = True
    result, active = resolve_combat_action_for_simulation(
        game,
        hero,
        "attack the Bell Warden",
        monster,
    )
    hero.combatant = asdict(active) if active else None
    assert active is None or active.hp == 0
    assert any("Bell Chorus" in line for line in result.events)
    assert any("Wisdom save" in line or "saving throw" in line.casefold() for line in result.events)


def test_scribe_tip_softens_bell_chorus_dc(monkeypatch):
    game, hero = _vault_hero(noisy=False)
    game.resolve_action(hero, "study the scribe's chalk notes", None)
    for _ in range(3):
        game._grant_xp(hero, 100)
    hero.location = "The Bell Warden's Pit"
    monster = build_monster("normal", "bell_warden")
    hero.in_combat = True
    hero.combatant = asdict(monster)
    monster.hp = 19
    seen_dc: list[int] = []

    def capture(character, request):
        seen_dc.append(request.dc)
        return _mock_wis(request.dc)

    monkeypatch.setattr(game, "resolve_saving_throw", capture)
    events, _ = maybe_bell_warden_phase_transition(game, hero, monster)
    assert seen_dc == [BELL_CHORUS_DC - 2]
    assert hero.quest_flags.get(FLAG_SCRIBE_CHORUS_TIP_SPENT)
    assert any("scribe" in line.casefold() for line in events)
    assert not chorus_prep_active(hero.quest_flags)
