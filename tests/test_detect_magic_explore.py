"""Detect Magic as multi-situation class approach: crypt wards + vault bells."""

from __future__ import annotations

import random
from dataclasses import asdict

from app.db import decode_character_state, encode_character_state
from app.director.scene_package import build_scene_package
from app.engine.bell_warden_boss import BELL_CHORUS_DC, maybe_bell_warden_phase_transition
from app.engine.chapter_one_prep import (
    FLAG_DETECT_MAGIC_CHORUS_TIP,
    FLAG_DETECT_MAGIC_CHORUS_TIP_SPENT,
    chorus_prep_active,
)
from app.engine.crypt_relic import FLAG_CLAIMED, FLAG_SARCOPHAGUS_INSPECTED, FLAG_SHADOW_SPAWNED
from app.engine.encounters import build_monster
from app.engine.equipment import load_character_state
from app.engine.saving_throws import SavingThrowResult
from app.engine.service import GameEngine


def _wizard():
    game = GameEngine(random.Random(77))
    hero = game.create_character(1, "Aura", "human", "wizard")
    # Ensure Detect Magic + a usable L1 slot.
    if "Detect Magic" not in (hero.known_spells or []):
        hero.known_spells = list(hero.known_spells or []) + ["Detect Magic"]
    if "Detect Magic" not in (hero.prepared_spells or []):
        hero.prepared_spells = list(hero.prepared_spells or []) + ["Detect Magic"]
    hero.spell_slots = {1: max(1, int((hero.spell_slots or {}).get(1, 0) or 0))}
    if hero.spell_slots.get(1, 0) < 1:
        hero.spell_slots[1] = 1
    return game, hero


def test_crypt_detect_magic_claims_relic_without_shadow_and_reloads():
    game, hero = _wizard()
    hero.location = "The Forgotten Crypt"
    game.resolve_action(hero, "inspect the cracked sarcophagus", None)
    assert hero.quest_flags.get(FLAG_SARCOPHAGUS_INSPECTED)

    pkg = build_scene_package(hero)
    assert "crypt.detect_magic_wards" in {i["interaction_id"] for i in pkg["interactions"]}

    slots_before = dict(hero.spell_slots)
    result, monster = game.resolve_action(hero, "reveal the wards with Detect Magic", None)
    assert result.state_changed
    assert monster is None
    assert hero.quest_flags.get(FLAG_CLAIMED)
    assert not hero.quest_flags.get(FLAG_SHADOW_SPAWNED)
    assert not hero.in_combat
    assert "Echo shard" in hero.inventory
    assert hero.spell_slots.get(1, 0) == slots_before.get(1, 0) - 1
    assert any("Detect Magic" in line for line in result.events)

    payload = encode_character_state(asdict(hero))
    restored = load_character_state(decode_character_state(payload))
    assert restored.quest_flags.get(FLAG_CLAIMED)
    assert "Echo shard" in restored.inventory


def test_vault_detect_magic_grants_chorus_tip_and_softens_save(monkeypatch):
    game, hero = _wizard()
    hero.location = "The Vault of Echoes"
    hero.quest_flags["vault_unlocked"] = True

    pkg = build_scene_package(hero)
    assert "vault.detect_magic_bells" in {i["interaction_id"] for i in pkg["interactions"]}

    result, _ = game.resolve_action(hero, "reveal the vault bells with Detect Magic", None)
    assert result.state_changed
    assert hero.quest_flags.get(FLAG_DETECT_MAGIC_CHORUS_TIP)
    assert chorus_prep_active(hero.quest_flags)

    for _ in range(3):
        game._grant_xp(hero, 100)
    hero.location = "The Bell Warden's Pit"
    monster = build_monster("normal", "bell_warden")
    hero.in_combat = True
    hero.combatant = asdict(monster)
    monster.hp = 19
    seen: list[int] = []

    def capture(character, request):
        seen.append(request.dc)
        return SavingThrowResult(
            ability="wisdom",
            dc=request.dc,
            d20_roll=18,
            second_d20=None,
            ability_modifier=0,
            proficiency_bonus=2,
            proficient=False,
            total=18,
            modifier=0,
            success=True,
            advantage=False,
            disadvantage=False,
            source="monster ability",
            source_id="bell_warden_bell_chorus",
            lucky_note="",
            natural_1=False,
            natural_20=False,
        )

    monkeypatch.setattr(game, "resolve_saving_throw", capture)
    events, _ = maybe_bell_warden_phase_transition(game, hero, monster)
    assert seen == [BELL_CHORUS_DC - 2]
    assert hero.quest_flags.get(FLAG_DETECT_MAGIC_CHORUS_TIP_SPENT)
    assert any("detect magic" in line.casefold() for line in events)


def test_crypt_unknown_detect_magic_does_not_attempt_a_skill_check(monkeypatch):
    game = GameEngine()
    hero = game.create_character(1, "Bram", "human", "fighter")
    hero.location = "The Forgotten Crypt"
    game.resolve_action(hero, "inspect the cracked sarcophagus", None)
    before = asdict(hero)

    def unexpected(*args, **kwargs):
        raise AssertionError("An unavailable spell must not roll a different action")

    monkeypatch.setattr(GameEngine, "skill_check", unexpected)
    result, monster = game.resolve_action(hero, "reveal the wards with Detect Magic", None)
    assert monster is None
    assert not result.state_changed
    assert not hero.quest_flags.get(FLAG_CLAIMED)
    assert hero.inventory == before["inventory"]
    assert hero.spell_slots == before["spell_slots"]
