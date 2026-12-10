"""Noisy vault free must not promise Caldus/Mara/prep a Warden reaction block."""

from __future__ import annotations

import random

from app.engine.chapter_one_prep import vault_approach_prep_facts, vault_pit_risk_summary
from app.engine.moral_choices import FLAG_FREED_PRISONER_NOISY
from app.engine.service import GameEngine


def _hero(**flags):
    game = GameEngine(random.Random(81))
    hero = game.create_character(1, "Bram", "human", "fighter")
    hero.quest_flags.update(flags)
    return game, hero


def test_prep_and_pit_summary_tell_truth_after_noisy_free():
    _, hero = _hero(
        mc_freed_prisoner=True,
        mc_freed_prisoner_noisy=True,
        vault_unlocked=True,
        vault_first_descent_story_awarded=True,
    )
    hero.location = "The Vault of Echoes"
    facts = " ".join(vault_approach_prep_facts(hero)).casefold()
    assert "noisy" in facts or "still has its reaction" in facts
    assert "cannot use a reaction" not in facts

    summary = vault_pit_risk_summary(hero).casefold()
    assert "keeps round-1 reaction" in summary or "noisy" in summary
    assert "no warden reaction in round 1" not in summary


def test_caldus_does_not_promise_breath_after_noisy_free():
    game, hero = _hero(
        mc_freed_prisoner=True,
        mc_freed_prisoner_noisy=True,
        bell_quest_complete=True,
        chapter_one_complete=True,
        caldus_warden_victory_reported=True,
    )
    hero.location = "The Shrine of the Forgotten"
    result, _ = game.resolve_action(hero, "talk to Caldus", None)
    assert result is not None
    joined = " ".join(result.events).casefold()
    assert "keeps its first-strike reaction" in joined or "vault heard" in joined
    assert "bought you a breath" not in joined
    assert "blocks the warden's first reaction" not in joined


def test_quiet_free_still_promises_breath_to_caldus():
    game, hero = _hero(
        mc_freed_prisoner=True,
        bell_quest_complete=True,
        chapter_one_complete=True,
        caldus_warden_victory_reported=True,
    )
    hero.location = "The Shrine of the Forgotten"
    assert not hero.quest_flags.get(FLAG_FREED_PRISONER_NOISY)
    result, _ = game.resolve_action(hero, "talk to Caldus", None)
    assert result is not None
    joined = " ".join(result.events).casefold()
    quiet_marks_reaction_block = (
        "bought you a breath" in joined
        or "blocks the warden's first reaction" in joined
        or "before the warden's first reaction" in joined
    )
    assert quiet_marks_reaction_block, joined
    assert "keeps its first-strike reaction" not in joined
