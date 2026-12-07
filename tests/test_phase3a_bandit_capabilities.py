"""Phase 3A — Bandit free-text skill fidelity + ScenePackage capability honesty."""

from __future__ import annotations

import random

import pytest

from app.director.bandit_open_intent import (
    bandit_open_intent_proposal,
    classify_social_skill,
)
from app.director.interpret import interpret_player_text
from app.director.lite_interpreter import lite_interpret
from app.director.scene_package import build_scene_package
from app.director.validator import validate_proposal
from app.engine.models import CharacterState
from app.engine.service import GameEngine
from app.engine.skill_challenges import FLAG_EVIDENCE, try_skill_challenge
from app.settings import Settings


def _camp_rogue() -> tuple[GameEngine, CharacterState]:
    game = GameEngine(random.Random(7))
    hero = game.create_character(1, "Nyx", "halfling", "rogue")
    hero.location = "The Bandit Camp"
    return game, hero


def test_capabilities_include_skills_and_expertise():
    _, hero = _camp_rogue()
    pkg = build_scene_package(hero)
    assert pkg is not None
    caps = pkg["capabilities"]
    assert "Stealth" in caps["skill_proficiencies"] or caps["expertise_skills"]
    assert caps["character_class"] == "rogue"
    assert "class_features" in caps


def test_persuade_free_text_rolls_persuasion_not_deception():
    game, hero = _camp_rogue()
    pkg = build_scene_package(hero)
    proposal = lite_interpret("I persuade the captain to let me pass.", pkg, language="en")
    assert proposal is not None
    assert proposal.interaction_id == "bandit.bluff_captain"
    assert proposal.ability == "Persuasion"
    assert proposal.normalized_action == "persuade the bandit captain"
    validated = validate_proposal(proposal, pkg, hero)
    assert validated.normalized_action == "persuade the bandit captain"
    result = try_skill_challenge(game, hero, validated.normalized_action)
    assert result is not None
    assert any("Persuasion" in line for line in result.events)


def test_intimidate_free_text_rolls_intimidation():
    game, hero = _camp_rogue()
    pkg = build_scene_package(hero)
    proposal = lite_interpret("I intimidate the bandit captain into backing down.", pkg)
    assert proposal is not None
    assert proposal.ability == "Intimidation"
    assert proposal.normalized_action == "intimidate the bandit captain"
    result = try_skill_challenge(game, hero, proposal.normalized_action)
    assert result is not None
    assert any("Intimidation" in line for line in result.events)


def test_generic_talk_prefers_trained_social_skill():
    _, hero = _camp_rogue()
    hero.skill_proficiencies = ["Intimidation", "Stealth"]
    pkg = build_scene_package(hero)
    assert classify_social_skill("I talk my way past the bandits.", pkg) == "Intimidation"


def test_channel_divinity_claim_at_camp_is_unsupported():
    _, hero = _camp_rogue()
    pkg = build_scene_package(hero)
    proposal = bandit_open_intent_proposal("I use Channel Divinity on the bandits.", pkg)
    assert proposal is not None
    assert proposal.unsupported is True
    validated = validate_proposal(proposal, pkg, hero)
    assert validated.unsupported is True


def test_natural_stealth_phrase_to_engine_and_persistence():
    game, hero = _camp_rogue()
    pkg = build_scene_package(hero)
    proposal = lite_interpret(
        "I quietly slip between the tents past the guards.",
        pkg,
        language="en",
    )
    assert proposal is not None
    assert proposal.interaction_id == "bandit.sneak_sentries"
    assert proposal.ability == "Stealth"
    result = try_skill_challenge(game, hero, proposal.normalized_action)
    assert result is not None
    assert result.state_changed is True
    assert hero.quest_flags.get("bandit_stealth_challenge_done") or hero.quest_flags.get(
        FLAG_EVIDENCE
    )


@pytest.mark.asyncio
async def test_interpret_pipeline_maps_persuade_without_mutation_on_clarify():
    settings = Settings()
    game, hero = _camp_rogue()
    before = dict(hero.quest_flags)
    result = await interpret_player_text(
        "What should I do about the camp?",
        hero,
        narration_tier="lite",
        settings=settings,
        language="en",
    )
    assert result.kind == "clarification"
    assert hero.quest_flags == before
    assert game is not None
