"""Prompt phrases for Chapter One moral choices must reach the engine.

The scene tells the player 'give potion', 'take gold', and 'leave the offering'.
Those lines used to come back as narrative_only and leave the choice untouched.
"""

from __future__ import annotations

import asyncio

from app.director.interpret import interpret_player_text
from app.engine.service import GameEngine
from app.settings import Settings


def _hero(location: str, **flags: bool):
    game = GameEngine()
    hero = game.create_character(1, "Mercy", "human", "fighter")
    hero.location = location
    hero.quest_flags.update(flags)
    return game, hero


def _interpret(hero, phrase: str):
    return asyncio.run(
        interpret_player_text(
            phrase,
            hero,
            narration_tier="lite",
            settings=Settings(),
            language="en",
        )
    )


def test_give_potion_helps_the_wounded_bandit_when_the_choice_is_offered():
    game, hero = _hero("The Bandit Camp", bandit_bounty_read=True)
    hero.inventory.append("healing potion")
    result = _interpret(hero, "give potion")
    assert result.kind == "normalized"
    assert result.proposal is not None
    assert result.proposal.interaction_id == "bandit.help_wounded"
    assert result.proposal.narrative_only is False
    turn, _ = game.resolve_action(hero, result.action_text, None)
    assert turn.state_changed
    assert hero.quest_flags.get("mc_helped_bandit") is True
    assert not any("potion" in item.casefold() for item in hero.inventory)


def test_give_the_healing_potion_uses_the_same_choice():
    _, hero = _hero("The Bandit Camp", bandit_bounty_read=True)
    result = _interpret(hero, "give the healing potion")
    assert result.kind == "normalized"
    assert result.proposal is not None
    assert result.proposal.interaction_id == "bandit.help_wounded"


def test_give_potion_stays_narrative_before_the_bandit_choice_is_offered():
    _, hero = _hero("The Bandit Camp")
    hero.inventory.append("healing potion")
    result = _interpret(hero, "give potion")
    assert result.kind == "narrative"
    assert result.proposal is not None
    assert result.proposal.narrative_only is True


def test_take_gold_pockets_the_altar_offering():
    game, hero = _hero("The Shrine of the Forgotten", bell_quest_accepted=True)
    gold_before = hero.gold
    result = _interpret(hero, "take gold")
    assert result.kind == "normalized"
    assert result.proposal is not None
    assert result.proposal.interaction_id == "shrine.altar_take"
    turn, _ = game.resolve_action(hero, result.action_text, None)
    assert turn.state_changed
    assert hero.quest_flags.get("mc_took_altar_gold") is True
    assert hero.gold == gold_before + 15


def test_leave_the_offering_respects_the_altar():
    game, hero = _hero("The Shrine of the Forgotten", bell_quest_accepted=True)
    result = _interpret(hero, "leave the offering")
    assert result.kind == "normalized"
    assert result.proposal is not None
    assert result.proposal.interaction_id == "shrine.altar_respect"
    turn, _ = game.resolve_action(hero, result.action_text, None)
    assert turn.state_changed
    assert hero.quest_flags.get("mc_respected_altar") is True
    assert hero.quest_flags.get("mc_took_altar_gold") is not True


def test_take_a_short_rest_does_not_pocket_the_altar_gold():
    _, hero = _hero("The Shrine of the Forgotten", bell_quest_accepted=True)
    result = _interpret(hero, "take a short rest")
    assert result.kind != "narrative"
    assert result.proposal is None or result.proposal.interaction_id != "shrine.altar_take"
