"""Pass 1C — bandit ledger briefing → Bell Chorus save preparation."""

from __future__ import annotations

from dataclasses import asdict

import pytest

from app.db import decode_character_state, encode_character_state
from app.director.scene_package import build_scene_package
from app.engine.bell_warden_boss import BELL_CHORUS_DC, maybe_bell_warden_phase_transition
from app.engine.chapter_one_prep import (
    FLAG_VAULT_BRIEFED_BANDITS,
    FLAG_VAULT_BRIEFED_BANDITS_SPENT,
    FLAG_WARDEN_BELL_WEAKNESS,
    apply_bell_warden_weakness_advantage,
    consume_bell_warden_weakness,
    prisoner_freed_blocks_enemy_reaction,
    try_echo_shard_vault,
    vault_hazard_dc_bonus,
)
from app.engine.combat_effects import VAULT_HAZARD_FLAG
from app.engine.encounters import build_monster
from app.engine.models import CharacterState
from app.engine.npc_presence import npc_presence_for_location
from app.engine.saving_throws import SavingThrowResult
from app.engine.service import GameEngine

SHRINE = "The Shrine of the Forgotten"
CANONICAL_LEDGER_TALK = "talk to Caldus about the bandit ledger"


def _shrine_hero(game: GameEngine | None = None, **flag_overrides) -> tuple[GameEngine, CharacterState]:
    game = game or GameEngine()
    hero = game.create_character(1, "Hero", "human", "fighter")
    hero.location = SHRINE
    hero.quest_flags.update(
        {
            "bandit_shrine_evidence": True,
            "bell_quest_complete": True,
            "vault_hint_given": True,
            "vault_unlocked": True,
        }
    )
    hero.quest_flags.update(flag_overrides)
    hero.inventory.append("Shrine goods ledger")
    return game, hero


def _ui_ids(pkg: dict) -> set[str]:
    return {s["interaction_id"] for s in pkg["ui_suggestions"]}


def _interaction_ids(pkg: dict) -> set[str]:
    return {i["interaction_id"] for i in pkg["interactions"]}


def test_evidence_unlocks_caldus_interaction_in_shrine():
    _, hero = _shrine_hero()
    pkg = build_scene_package(hero)
    assert pkg
    assert "shrine.present_bandit_ledger" in _ui_ids(pkg)
    assert "shrine.present_bandit_ledger" in _interaction_ids(pkg)
    suggestion = next(
        s for s in pkg["ui_suggestions"] if s["interaction_id"] == "shrine.present_bandit_ledger"
    )
    assert suggestion["action"] == CANONICAL_LEDGER_TALK
    assert any(
        "ledger" in fact.casefold() and "caldus" in fact.casefold()
        for fact in pkg["description_facts"]
    )
    hero.in_combat = True
    pkg_combat = build_scene_package(hero)
    assert "shrine.present_bandit_ledger" not in _ui_ids(pkg_combat)


@pytest.mark.parametrize(
    "flags",
    [
        {"bandit_shrine_evidence": False},
        {"bell_quest_complete": False},
        {"vault_hint_given": False, "vault_unlocked": False},
        {FLAG_VAULT_BRIEFED_BANDITS: True},
    ],
)
def test_missing_prereqs_hide_ledger_chip(flags):
    base = {
        "bandit_shrine_evidence": True,
        "bell_quest_complete": True,
        "vault_hint_given": True,
    }
    base.update(flags)
    _, hero = _shrine_hero(**{k: v for k, v in base.items()})
    pkg = build_scene_package(hero)
    assert "shrine.present_bandit_ledger" not in _ui_ids(pkg)


def test_caldus_ledger_after_echo_silence_skips_bell_warden_prep():
    game, hero = _shrine_hero(
        chapter_one_complete=True,
        echo_ward_complete=True,
        echo_ward_silenced=True,
    )
    result, _ = game.resolve_action(hero, CANONICAL_LEDGER_TALK, None)
    assert result.state_changed
    joined = " ".join(result.events).casefold()
    assert "when the bell warden rings" not in joined
    assert "ease your first wisdom save" not in joined
    assert "silenc" in joined or "warning" in joined
    assert hero.quest_flags.get(FLAG_VAULT_BRIEFED_BANDITS)


def test_caldus_accepts_ledger_once():
    game, hero = _shrine_hero()
    xp0 = hero.xp
    gold0 = hero.gold
    hp0 = hero.hp
    first, _ = game.resolve_action(hero, CANONICAL_LEDGER_TALK, None)
    assert first.state_changed
    assert hero.quest_flags.get(FLAG_VAULT_BRIEFED_BANDITS)
    assert hero.xp == xp0
    assert hero.gold == gold0
    assert hero.hp == hp0
    assert not any("level" in e.casefold() and "up" in e.casefold() for e in first.events)
    joined = " ".join(first.events).casefold()
    assert "bell chorus" in joined
    assert "ledger" in joined

    second, _ = game.resolve_action(hero, CANONICAL_LEDGER_TALK, None)
    assert not second.state_changed
    assert hero.quest_flags.get(FLAG_VAULT_BRIEFED_BANDITS)
    assert hero.xp == xp0
    assert hero.gold == gold0


def test_free_text_ledger_talk_sets_prep_flag():
    game, hero = _shrine_hero()
    result, _ = game.resolve_action(hero, "I show Caldus the ledger from the bandit camp", None)
    assert result.state_changed
    assert hero.quest_flags.get(FLAG_VAULT_BRIEFED_BANDITS)


def test_no_shortcut_without_prerequisites():
    game = GameEngine()
    hero = game.create_character(1, "Hero", "human", "fighter")
    hero.location = SHRINE
    hero.quest_flags["bell_quest_complete"] = True
    hero.quest_flags["vault_unlocked"] = True
    result, _ = game.resolve_action(hero, CANONICAL_LEDGER_TALK, None)
    assert not hero.quest_flags.get(FLAG_VAULT_BRIEFED_BANDITS)

    game2, hero2 = _shrine_hero()
    hero2.location = "The Goblin Market"
    result2, _ = game2.resolve_action(hero2, CANONICAL_LEDGER_TALK, None)
    assert not hero2.quest_flags.get(FLAG_VAULT_BRIEFED_BANDITS)

    game3, hero3 = _shrine_hero()
    hero3.in_combat = True
    result3, _ = game3.resolve_action(hero3, CANONICAL_LEDGER_TALK, None)
    assert not hero3.quest_flags.get(FLAG_VAULT_BRIEFED_BANDITS)

    game4, hero4 = _shrine_hero()
    hero4.quest_flags.pop("vault_hint_given", None)
    hero4.quest_flags.pop("vault_unlocked", None)
    result4, _ = game4.resolve_action(hero4, CANONICAL_LEDGER_TALK, None)
    assert not hero4.quest_flags.get(FLAG_VAULT_BRIEFED_BANDITS)


def _warden_setup(prep: bool = False, spent: bool = False):
    game = GameEngine()
    hero = game.create_character(1, "Hero", "human", "fighter")
    hero.quest_flags = {"vault_unlocked": True}
    if prep:
        hero.quest_flags[FLAG_VAULT_BRIEFED_BANDITS] = True
    if spent:
        hero.quest_flags[FLAG_VAULT_BRIEFED_BANDITS_SPENT] = True
    hero.in_combat = True
    monster = build_monster("normal", "bell_warden")
    monster.hp = 19
    hero.combatant = asdict(monster)
    return game, hero, monster


def test_bell_chorus_uses_dc_11_with_preparation(monkeypatch):
    game, hero, monster = _warden_setup(prep=True)
    captured: list = []

    def _capture_save(_character, request):
        captured.append(request)
        return SavingThrowResult(
            ability="wisdom",
            dc=request.dc,
            d20_roll=12,
            second_d20=None,
            ability_modifier=0,
            proficiency_bonus=2,
            proficient=False,
            total=12,
            modifier=0,
            success=False,
            advantage=False,
            disadvantage=False,
            source=request.source,
            source_id=request.source_id,
            lucky_note="",
            natural_1=False,
            natural_20=False,
        )

    monkeypatch.setattr(game, "resolve_saving_throw", _capture_save)
    game._begin_turn_resolution()
    game._record_resolution_beat({"kind": "attack", "actor": "hero"})
    events, facts = maybe_bell_warden_phase_transition(game, hero, monster)
    game._record_resolution_beat({"kind": "attack", "actor": "enemy"})
    assert captured
    assert captured[0].ability == "wisdom"
    assert captured[0].dc == BELL_CHORUS_DC - 2
    assert captured[0].source_id == "bell_warden_bell_chorus"
    assert facts["save"]["dc"] == BELL_CHORUS_DC - 2
    assert hero.quest_flags.get(FLAG_VAULT_BRIEFED_BANDITS_SPENT)
    joined = " ".join(events).casefold()
    assert "caldus" in joined

    # The boss resolver records the save immediately in the shared event stream.
    from app.engine.models import TurnResult

    finalized = game._finalize_turn_result(
        TurnResult("attack Bell Warden", events, True, class_facts=facts),
        character=hero,
        monster=monster,
    )
    chorus_beats = [
        beat
        for beat in finalized.resolution.get("beats", [])
        if beat.get("kind") == "saving_throw"
        and beat.get("source_id") == "bell_warden_bell_chorus"
    ]
    assert len(chorus_beats) == 1
    assert chorus_beats[0]["dc"] == 11
    assert chorus_beats[0]["roll"]["natural"] == 12
    all_beats = finalized.resolution["beats"]
    assert all_beats.index(chorus_beats[0]) < next(
        index for index, beat in enumerate(all_beats) if beat.get("actor") == "enemy"
    )


def test_bell_chorus_stays_dc_13_without_preparation(monkeypatch):
    game, hero, monster = _warden_setup(prep=False)
    captured: list = []

    def _capture_save(_character, request):
        captured.append(request)
        return SavingThrowResult(
            ability="wisdom",
            dc=request.dc,
            d20_roll=14,
            second_d20=None,
            ability_modifier=0,
            proficiency_bonus=2,
            proficient=False,
            total=14,
            modifier=0,
            success=True,
            advantage=False,
            disadvantage=False,
            source=request.source,
            source_id=request.source_id,
            lucky_note="",
            natural_1=False,
            natural_20=False,
        )

    monkeypatch.setattr(game, "resolve_saving_throw", _capture_save)
    events, facts = maybe_bell_warden_phase_transition(game, hero, monster)
    assert captured[0].dc == BELL_CHORUS_DC
    assert facts["save"]["dc"] == BELL_CHORUS_DC
    assert not hero.quest_flags.get(FLAG_VAULT_BRIEFED_BANDITS_SPENT)
    joined = " ".join(events).casefold()
    assert "caldus" not in joined


def test_preparation_is_one_use(monkeypatch):
    game, hero, monster = _warden_setup(prep=True, spent=True)
    captured: list = []

    def _capture_save(_character, request):
        captured.append(request.dc)
        return SavingThrowResult(
            ability="wisdom",
            dc=request.dc,
            d20_roll=14,
            second_d20=None,
            ability_modifier=0,
            proficiency_bonus=2,
            proficient=False,
            total=14,
            modifier=0,
            success=True,
            advantage=False,
            disadvantage=False,
            source=request.source,
            source_id=request.source_id,
            lucky_note="",
            natural_1=False,
            natural_20=False,
        )

    monkeypatch.setattr(game, "resolve_saving_throw", _capture_save)
    maybe_bell_warden_phase_transition(game, hero, monster)
    assert captured == [BELL_CHORUS_DC]


def test_prep_flags_persist_through_encode_decode():
    _, hero = _shrine_hero()
    hero.quest_flags[FLAG_VAULT_BRIEFED_BANDITS] = True
    hero.quest_flags[FLAG_VAULT_BRIEFED_BANDITS_SPENT] = True
    blob = encode_character_state(asdict(hero))
    reloaded = CharacterState(**decode_character_state(blob))
    assert reloaded.quest_flags.get(FLAG_VAULT_BRIEFED_BANDITS)
    assert reloaded.quest_flags.get(FLAG_VAULT_BRIEFED_BANDITS_SPENT)


def test_npc_dossier_includes_ledger_briefing():
    dossier = npc_presence_for_location(
        SHRINE,
        {FLAG_VAULT_BRIEFED_BANDITS: True, "bell_quest_complete": True},
    )
    caldus = next(n for n in dossier if n["id"] == "caldus")
    joined = " ".join(caldus["knows"]).casefold()
    assert "ledger" in joined
    assert "bell chorus" in joined


def test_existing_prep_mechanics_unchanged():
    game = GameEngine()
    hero = game.create_character(1, "Sage", "human", "wizard")
    hero.location = "The Vault of Echoes"
    hero.inventory.append("Echo shard")
    shard = try_echo_shard_vault(hero, "use echo shard on the bells")
    assert shard and shard.state_changed
    assert hero.quest_flags.get(FLAG_WARDEN_BELL_WEAKNESS)
    assert apply_bell_warden_weakness_advantage(hero, "bell_warden")
    consume_bell_warden_weakness(hero, "bell_warden")

    hero.quest_flags["mc_abandoned_prisoner"] = True
    assert vault_hazard_dc_bonus(hero.quest_flags) == 2

    hero.quest_flags["mc_freed_prisoner"] = True
    hero.combatant = {"template_key": "bell_warden", "hp": 10, "max_hp": 20, "armor_class": 10}
    hero.combat_round = 1
    assert prisoner_freed_blocks_enemy_reaction(hero)
