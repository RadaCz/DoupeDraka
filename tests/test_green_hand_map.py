"""Shrine map-fragment follow-up: green hand fence brand (exploration depth)."""

import random

from app.campaign_facts import (
    FACT_GREEN_HAND_LORE,
    FACT_GREEN_HAND_SMUDGED,
    FACT_STATUS_ACTIVE,
    FACT_STATUS_FULFILLED,
    recall_campaign_facts,
)
from app.director.scene_package import build_scene_package
from app.engine.discoveries import (
    FLAG_GREEN_HAND_LORE,
    FLAG_GREEN_HAND_SMUDGED,
    SHRINE_CLUE_FLAG,
    location_slug,
)
from app.engine.models import RollResult
from app.engine.service import GameEngine
from app.engine.skill_challenges import (
    BANDIT_CAMP,
    FLAG_ALERTED,
    FLAG_EVIDENCE,
    SOCIAL_DC,
)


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
    assert any("before you confront" in line.casefold() for line in first.events)
    again, _ = game.resolve_action(hero, "ask Caldus about the green hand", None)
    assert not again.state_changed
    assert "already know" in " ".join(again.events).casefold()


def test_study_map_fragment_fail_forward_then_caldus(monkeypatch):
    game, hero = _shrine_with_bowl_clue()
    rolls = {"n": 0}

    def always_fail(self, character, skill, dc):
        rolls["n"] += 1
        return RollResult("1d20", (2,), 0, 2), False, ""

    monkeypatch.setattr(GameEngine, "skill_check", always_fail)
    fail, _ = game.resolve_action(hero, "study the map fragment", None)
    assert fail.state_changed
    assert hero.quest_flags[FLAG_GREEN_HAND_SMUDGED]
    assert not hero.quest_flags.get(FLAG_GREEN_HAND_LORE)
    assert any("smear" in line.casefold() for line in fail.events)
    assert not any("studying the fragment again" in line.casefold() for line in fail.events)
    assert rolls["n"] == 1

    smudged = next(r for r in hero.campaign_facts if r["fact_id"] == FACT_GREEN_HAND_SMUDGED)
    assert smudged["status"] == FACT_STATUS_ACTIVE

    # Second study must not re-roll — Caldus remains the fail-forward path.
    blocked, _ = game.resolve_action(hero, "study the map fragment", None)
    assert not blocked.state_changed
    assert rolls["n"] == 1
    assert any("already smeared" in line.casefold() for line in blocked.events)
    assert any("ask caldus" in line.casefold() for line in blocked.events)

    finish, _ = game.resolve_action(hero, "ask Caldus about the green hand", None)
    assert finish.state_changed
    assert hero.quest_flags[FLAG_GREEN_HAND_LORE]
    assert not hero.quest_flags.get(FLAG_GREEN_HAND_SMUDGED)
    assert any("smudged" in line.casefold() for line in finish.events)

    smudged_after = next(r for r in hero.campaign_facts if r["fact_id"] == FACT_GREEN_HAND_SMUDGED)
    assert smudged_after["status"] == FACT_STATUS_FULFILLED
    lore = next(r for r in hero.campaign_facts if r["fact_id"] == FACT_GREEN_HAND_LORE)
    assert lore["status"] == FACT_STATUS_ACTIVE

    recall = recall_campaign_facts(hero, location="The Shrine of the Forgotten")
    recall_ids = {r["fact_id"] for r in recall}
    assert FACT_GREEN_HAND_LORE in recall_ids
    assert FACT_GREEN_HAND_SMUDGED not in recall_ids


def test_study_map_fragment_success_grants_lore(monkeypatch):
    game, hero = _shrine_with_bowl_clue()

    def always_pass(self, character, skill, dc):
        return RollResult("1d20", (18,), 4, 22), True, ""

    monkeypatch.setattr(GameEngine, "skill_check", always_pass)
    ok, _ = game.resolve_action(hero, "study the map fragment", None)
    assert ok.state_changed
    assert hero.quest_flags[FLAG_GREEN_HAND_LORE]
    assert any("investigation" in line.casefold() for line in ok.events)
    assert any("before you confront" in line.casefold() for line in ok.events)
    # Clue is structured evidence, not a pack item.
    assert not any("map fragment" in item.casefold() for item in hero.inventory)


def test_cleric_map_study_chip_rolls_history(monkeypatch):
    """Default cleric is History-trained — the map chip must not force untrained Investigation."""
    from app.engine.discoveries import (
        preferred_green_hand_study_action,
        preferred_green_hand_study_skill,
    )

    game = GameEngine(random.Random(19))
    hero = game.create_character(1, "Sera", "human", "cleric")
    hero.location = "The Shrine of the Forgotten"
    hero.quest_flags[SHRINE_CLUE_FLAG] = True
    assert "History" in hero.skill_proficiencies
    assert "Investigation" not in hero.skill_proficiencies
    assert preferred_green_hand_study_action(hero) == "recall the map fragment's history"
    assert preferred_green_hand_study_skill(hero) == "History"

    chip = next(
        row
        for row in build_scene_package(hero)["ui_suggestions"]
        if row["interaction_id"] == "shrine.study_map_fragment"
    )
    assert chip["action"] == "recall the map fragment's history"

    seen: list[str] = []

    def capture(self, character, skill, dc):
        seen.append(skill)
        return RollResult("1d20", (18,), 4, 22), True, ""

    monkeypatch.setattr(GameEngine, "skill_check", capture)
    ok, _ = game.resolve_action(hero, chip["action"], None)
    assert ok.state_changed
    assert seen == ["History"]
    assert hero.quest_flags[FLAG_GREEN_HAND_LORE]
    assert any("history check" in line.casefold() for line in ok.events)


def test_green_hand_lowers_bandit_social_dc(monkeypatch):
    game, hero = _shrine_with_bowl_clue()
    hero.quest_flags[FLAG_GREEN_HAND_LORE] = True
    hero.location = BANDIT_CAMP
    captured = {}

    def capture(self, character, skill, dc):
        captured["dc"] = dc
        return RollResult("1d20", (18,), 2, 20), True, ""

    monkeypatch.setattr(GameEngine, "skill_check", capture)
    result, _ = game.resolve_action(hero, "bluff the bandit captain", None)
    assert captured["dc"] == SOCIAL_DC - 2
    assert captured["dc"] == 12
    assert hero.quest_flags[FLAG_EVIDENCE]
    skill = (result.save_facts or {}).get("skill") or {}
    assert skill.get("challenge_id") == "bandit_camp_social"
    assert skill.get("success") is True
    assert skill.get("dc") == 12
    finalized = game._finalize_turn_result(result, character=hero, monster=None)
    beats = (finalized.resolution or {}).get("beats") or []
    check = next((b for b in beats if b.get("kind") == "check"), None)
    assert check is not None
    assert check.get("challenge_id") == "bandit_camp_social"
    assert check.get("success") is True
    assert check.get("dc") == 12


def test_green_hand_and_alert_modifiers_combine(monkeypatch):
    """Alerted camp (+2) and green-hand lore (−2) cancel to base social DC."""
    game, hero = _shrine_with_bowl_clue()
    hero.quest_flags[FLAG_GREEN_HAND_LORE] = True
    hero.quest_flags[FLAG_ALERTED] = True
    hero.location = BANDIT_CAMP
    captured = {}

    def capture(self, character, skill, dc):
        captured["dc"] = dc
        return RollResult("1d20", (18,), 2, 20), True, ""

    monkeypatch.setattr(GameEngine, "skill_check", capture)
    game.resolve_action(hero, "intimidate the bandit captain", None)
    assert captured["dc"] == SOCIAL_DC


def test_scene_package_offers_green_hand_chips_after_bowl():
    _, hero = _shrine_with_bowl_clue()
    ids = {s["interaction_id"] for s in build_scene_package(hero)["ui_suggestions"]}
    assert "shrine.ask_green_hand" in ids
    assert "shrine.study_map_fragment" in ids
    assert "shrine.inspect_bowl" not in ids

    hero.quest_flags[FLAG_GREEN_HAND_SMUDGED] = True
    ids_smudged = {s["interaction_id"] for s in build_scene_package(hero)["ui_suggestions"]}
    assert "shrine.ask_green_hand" in ids_smudged
    assert "shrine.study_map_fragment" not in ids_smudged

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
