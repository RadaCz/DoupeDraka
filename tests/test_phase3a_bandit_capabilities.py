"""Phase 3A — Bandit free-text skill fidelity + ScenePackage capability honesty."""

from __future__ import annotations

import random
from dataclasses import asdict

import pytest

from app.director.bandit_open_intent import (
    bandit_open_intent_proposal,
    classify_social_skill,
)
from app.director.interpret import interpret_player_text
from app.director.lite_interpreter import lite_interpret
from app.director.scene_package import build_scene_package
from app.director.validator import validate_proposal
from app.engine.combat_action_economy import reset_player_turn_economy
from app.engine.encounters import build_monster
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
    assert result.save_facts and result.save_facts.get("skill", {}).get("skill") == "Persuasion"


def test_bluff_free_text_rolls_deception():
    game, hero = _camp_rogue()
    pkg = build_scene_package(hero)
    proposal = lite_interpret("I lie to the bandit captain about being a messenger.", pkg)
    assert proposal is not None
    assert proposal.ability == "Deception"
    assert proposal.normalized_action == "bluff the bandit captain"
    result = try_skill_challenge(game, hero, proposal.normalized_action)
    assert result is not None
    assert any("Deception" in line for line in result.events)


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


def test_generic_talk_asks_clarification_not_silent_skill():
    _, hero = _camp_rogue()
    hero.skill_proficiencies = ["Intimidation", "Stealth"]
    pkg = build_scene_package(hero)
    assert classify_social_skill("I talk my way past the bandits.", pkg) is None
    proposal = lite_interpret("I talk my way past the bandits.", pkg, language="en")
    assert proposal is not None
    assert proposal.needs_clarification is True
    assert proposal.clarification_question
    assert "persuade" in proposal.clarification_question.casefold()
    assert "intimidate" in proposal.clarification_question.casefold()


def test_class_power_text_does_not_block_engine_passthrough():
    """Bandit Open Intent must not reject Second Wind — combat uses GameEngine."""
    _, hero = _camp_rogue()
    pkg = build_scene_package(hero)
    assert bandit_open_intent_proposal("second wind", pkg) is None
    proposal = lite_interpret("second wind", pkg, language="en")
    # Bare class-feature stub is not scene-bound unsupported.
    assert proposal is None or not proposal.unsupported


@pytest.mark.asyncio
async def test_second_wind_at_bandit_camp_in_combat_reaches_engine():
    settings = Settings()
    game = GameEngine(random.Random(11))
    hero = game.create_character(1, "Gareth", "human", "fighter")
    hero.location = "The Bandit Camp"
    hero.hp = 6
    hero.second_wind_available = True
    monster = build_monster(hero.difficulty, "bandit_captain_alerted")
    hero.in_combat = True
    hero.combat_turn = "player"
    hero.combat_round = 1
    hero.combatant = asdict(monster)
    reset_player_turn_economy(hero)
    hero.combat_flags["action_used"] = True
    before = dict(hero.quest_flags)
    result = await interpret_player_text(
        "second wind",
        hero,
        narration_tier="lite",
        settings=settings,
        language="en",
    )
    assert result.kind in ("passthrough", "normalized")
    assert result.kind != "unsupported"
    assert hero.quest_flags == before
    # Engine resolve still heals when action already spent.
    turn, _ = game.resolve_action(hero, "second wind", monster)
    assert turn.state_changed is True
    assert hero.hp > 6
    assert hero.second_wind_available is False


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
    skill = (result.save_facts or {}).get("skill") or {}
    assert skill.get("skill") == "Stealth"
    assert "success" in skill


def test_persuasion_failure_persists_challenge_done_without_evidence():
    game = GameEngine(random.Random(1))  # low rolls
    hero = game.create_character(1, "Nyx", "halfling", "rogue")
    hero.location = "The Bandit Camp"
    hero.abilities = {**hero.abilities, "charisma": 8}
    result = try_skill_challenge(game, hero, "persuade the bandit captain")
    assert result is not None
    assert result.state_changed is True
    assert hero.quest_flags.get("bandit_social_challenge_done")
    skill = (result.save_facts or {}).get("skill") or {}
    assert skill.get("skill") == "Persuasion"
    if not skill.get("success"):
        assert not hero.quest_flags.get(FLAG_EVIDENCE)
        assert hero.quest_flags.get("bandit_camp_alerted")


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
