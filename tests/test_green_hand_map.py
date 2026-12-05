"""Shrine map-fragment follow-up: green hand fence brand (exploration depth)."""

import random

from app.director.scene_package import build_scene_package
from app.engine.discoveries import (
    FLAG_GREEN_HAND_LORE,
    FLAG_GREEN_HAND_SMUDGED,
    SHRINE_CLUE_FLAG,
    clue_flag,
    location_slug,
)
from app.engine.models import RollResult
from app.engine.service import GameEngine
from app.engine.skill_challenges import BANDIT_CAMP, FLAG_EVIDENCE, SOCIAL_DC


def _shrine_with_bowl_clue():
    game = GameEngine(random.Random(17))
    hero = game.create_character(1, "Reader", "human", "fighter")
    hero.location = "The Shrine of the Forgotten"
    hero.quest_flags[SHRINE_CLUE_FLAG] = True
    return game, hero


def test_ask_caldus_identifies_green_hand_once():
    game, hero = _shrine_with_bowl_clue()
    first, _ = game.resolve_action(hero, "ask Caldus about the green hand", None)
    assert first.state_changed
    assert hero.quest_flags[FLAG_GREEN_HAND_LORE]
    assert any("fence brand" in line.casefold() for line in first.events)
    again, _ = game.resolve_action(hero, "ask Caldus about the green hand", None)
    assert not again.state_changed
    assert "already know" in " ".join(again.events).casefold()


def test_study_map_fragment_fail_forward_then_caldus(monkeypatch):
    game, hero = _shrine_with_bowl_clue()

    def always_fail(self, character, skill, dc):
        return RollResult("1d20", (2,), 0, 2), False, ""

    monkeypatch.setattr(GameEngine, "skill_check", always_fail)
    fail, _ = game.resolve_action(hero, "study the map fragment", None)
    assert fail.state_changed
    assert hero.quest_flags[FLAG_GREEN_HAND_SMUDGED]
    assert not hero.quest_flags.get(FLAG_GREEN_HAND_LORE)
    assert any("smear" in line.casefold() for line in fail.events)

    finish, _ = game.resolve_action(hero, "ask Caldus about the green hand", None)
    assert finish.state_changed
    assert hero.quest_flags[FLAG_GREEN_HAND_LORE]
    assert not hero.quest_flags.get(FLAG_GREEN_HAND_SMUDGED)
    assert any("smudged" in line.casefold() for line in finish.events)


def test_study_map_fragment_success_grants_lore(monkeypatch):
    game, hero = _shrine_with_bowl_clue()

    def always_pass(self, character, skill, dc):
        return RollResult("1d20", (18,), 4, 22), True, ""

    monkeypatch.setattr(GameEngine, "skill_check", always_pass)
    ok, _ = game.resolve_action(hero, "study the map fragment", None)
    assert ok.state_changed
    assert hero.quest_flags[FLAG_GREEN_HAND_LORE]
    assert any("investigation" in line.casefold() for line in ok.events)


def test_green_hand_lowers_bandit_social_dc(monkeypatch):
    game, hero = _shrine_with_bowl_clue()
    hero.quest_flags[FLAG_GREEN_HAND_LORE] = True
    hero.location = BANDIT_CAMP
    captured = {}

    def capture(self, character, skill, dc):
        captured["dc"] = dc
        return RollResult("1d20", (18,), 2, 20), True, ""

    monkeypatch.setattr(GameEngine, "skill_check", capture)
    game.resolve_action(hero, "bluff the bandit captain", None)
    assert captured["dc"] == SOCIAL_DC - 2
    assert hero.quest_flags[FLAG_EVIDENCE]


def test_scene_package_offers_green_hand_chips_after_bowl():
    _, hero = _shrine_with_bowl_clue()
    ids = {s["interaction_id"] for s in build_scene_package(hero)["ui_suggestions"]}
    assert "shrine.ask_green_hand" in ids
    assert "shrine.study_map_fragment" in ids
    assert "shrine.inspect_bowl" not in ids

    hero.quest_flags[FLAG_GREEN_HAND_LORE] = True
    ids_after = {s["interaction_id"] for s in build_scene_package(hero)["ui_suggestions"]}
    assert "shrine.ask_green_hand" not in ids_after
    assert "shrine.study_map_fragment" not in ids_after


def test_nib_reacts_to_green_hand_brand():
    game, hero = _shrine_with_bowl_clue()
    hero.quest_flags[FLAG_GREEN_HAND_LORE] = True
    hero.quest_flags["bell_quest_accepted"] = True
    hero.location = "The Goblin Market"
    talk, _ = game.resolve_action(hero, "talk to Nib", None)
    assert "green hand" in " ".join(talk.events).casefold()


def test_exhausted_shrine_explore_points_at_green_hand():
    game, hero = _shrine_with_bowl_clue()
    # Exhaust primary discoveries (track + clue already for shrine clue; set track too)
    hero.quest_flags[f"disc_track_{location_slug(hero.location)}"] = True
    game.roll = lambda dice, modifier=0, critical=False: RollResult(dice, (5,), modifier, 5 + modifier)
    result, _ = game.resolve_action(hero, "look around", None)
    joined = " ".join(result.events).casefold()
    assert "green hand" in joined or "map fragment" in joined


def test_fail_forward_attack_captain_outranks_moral_chips():
    """After both skill paths fail, combat must lead chips — not the wounded-bandit moral beat."""
    game = GameEngine(random.Random(9))
    hero = game.create_character(1, "Camp", "human", "fighter")
    hero.location = BANDIT_CAMP
    hero.quest_flags.update(
        {
            "bandit_bounty_read": True,
            "bandit_stealth_challenge_done": True,
            "bandit_social_challenge_done": True,
            "bandit_camp_alerted": True,
        }
    )
    ordered = build_scene_package(hero)["ui_suggestions"]
    assert ordered[0]["interaction_id"] == "bandit.attack_captain"
    assert ordered[0]["priority"] >= 90
    moral_ids = {s["interaction_id"] for s in ordered if "wounded" in s["interaction_id"]}
    assert moral_ids  # still offered, just not first
