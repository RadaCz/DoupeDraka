"""Leave/return: emptied Bandit Camp stash still changes vault prep."""

from __future__ import annotations

from dataclasses import asdict

from app.db import decode_character_state, encode_character_state
from app.director.scene_package import build_scene_package
from app.engine.bell_warden_boss import BELL_CHORUS_DC, maybe_bell_warden_phase_transition
from app.engine.chapter_one_prep import FLAG_CAMP_CHORUS_TIP, FLAG_CAMP_CHORUS_TIP_SPENT, chorus_prep_active
from app.engine.encounters import build_monster
from app.engine.equipment import load_character_state
from app.engine.saving_throws import SavingThrowResult
from app.engine.service import GameEngine
from app.engine.skill_challenges import CAPTAIN_STASH_GOLD_GP, FLAG_CAPTAIN_STASH_LOOTED


def test_return_stash_grants_gold_chorus_tip_and_reloads(monkeypatch):
    game = GameEngine()
    hero = game.create_character(1, "Returner", "human", "fighter")
    hero.location = "The Bandit Camp"
    hero.quest_flags["bandit_shrine_evidence"] = True
    gold_before = hero.gold

    pkg = build_scene_package(hero)
    assert "bandit.search_captain_stash" in {i["interaction_id"] for i in pkg["interactions"]}

    result, _ = game.resolve_action(hero, "search the captain's abandoned stash", None)
    assert result.state_changed
    assert hero.quest_flags.get(FLAG_CAPTAIN_STASH_LOOTED)
    assert hero.quest_flags.get(FLAG_CAMP_CHORUS_TIP)
    assert hero.gold == gold_before + CAPTAIN_STASH_GOLD_GP
    assert chorus_prep_active(hero.quest_flags)
    assert any("chorus" in line.casefold() for line in result.events)

    payload = encode_character_state(asdict(hero))
    restored = load_character_state(decode_character_state(payload))
    assert restored.quest_flags.get(FLAG_CAPTAIN_STASH_LOOTED)
    assert restored.quest_flags.get(FLAG_CAMP_CHORUS_TIP)
    assert chorus_prep_active(restored.quest_flags)

    for _ in range(3):
        game._grant_xp(restored, 100)
    restored.location = "The Bell Warden's Pit"
    monster = build_monster("normal", "bell_warden")
    restored.in_combat = True
    restored.combatant = asdict(monster)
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
    events, _ = maybe_bell_warden_phase_transition(game, restored, monster)
    assert seen == [BELL_CHORUS_DC - 2]
    assert restored.quest_flags.get(FLAG_CAMP_CHORUS_TIP_SPENT)
    assert any("captain" in line.casefold() or "scrap" in line.casefold() for line in events)


def test_stash_requires_evidence_first():
    game = GameEngine()
    hero = game.create_character(1, "Early", "human", "fighter")
    hero.location = "The Bandit Camp"
    result, _ = game.resolve_action(hero, "search the captain's abandoned stash", None)
    assert not result.state_changed
    assert not hero.quest_flags.get(FLAG_CAPTAIN_STASH_LOOTED)
