"""Goblin Market bell choices use the shared social resolver and durable world state."""

from __future__ import annotations

from dataclasses import asdict
import random

from app.db import decode_character_state, encode_character_state
from app.director.lite_interpreter import lite_interpret
from app.director.scene_package import build_scene_package
from app.engine.chapter_one_prep import FLAG_VAULT_BRIEFED_BANDITS
from app.engine.models import CharacterState, RollResult
from app.engine.nib_ledger_bargain import (
    FLAG_NIB_LEDGER_BARGAIN_RESOLVED,
    FLAG_NIB_LEDGER_TRADED_FOR_BELL,
    nib_ledger_bargain_eligible,
)
from app.engine.service import GameEngine

MARKET = "The Goblin Market"
LEDGER = "Shrine goods ledger"


def _market_hero(*, class_key: str = "fighter") -> tuple[GameEngine, CharacterState]:
    game = GameEngine(random.Random(101))
    hero = game.create_character(1, "Market Test", "human", class_key)
    hero.location = MARKET
    hero.quest_flags["bell_quest_accepted"] = True
    hero.skill_proficiencies = []
    hero.abilities["charisma"] = 10
    return game, hero


def _fixed_d20(monkeypatch, natural: int) -> list[tuple[str, int]]:
    rolls: list[tuple[str, int]] = []

    def roll(_game, dice: str, modifier: int, critical: bool = False) -> RollResult:
        assert dice == "1d20"
        assert not critical
        rolls.append((dice, modifier))
        return RollResult(dice, (natural,), modifier, natural + modifier)

    monkeypatch.setattr(GameEngine, "roll", roll)
    return rolls


def test_persuasion_failure_spends_only_that_approach_and_token_proof_survives_reload(monkeypatch):
    game, hero = _market_hero()
    rolls = _fixed_d20(monkeypatch, 1)

    failed, _ = game.resolve_action(hero, "ask Nib about the shrine bell", None)
    assert failed.state_changed
    assert failed.save_facts["skill"] == {
        "challenge_id": "nib_bell_social",
        "skill": "Persuasion",
        "dc": 12,
        "total": 1,
        "success": False,
    }
    assert hero.quest_flags["nib_bell_persuasion_failed"]
    assert not hero.quest_flags.get("bell_acquired")
    assert not any(item.casefold() == "shrine bell" for item in hero.inventory)
    assert "different appeal or proof" in " ".join(failed.events)

    repeated, _ = game.resolve_action(hero, "ask Nib about the shrine bell", None)
    assert not repeated.state_changed
    assert len(rolls) == 1
    assert "will not work a second time" in " ".join(repeated.events)
    package = build_scene_package(hero)
    assert package is not None
    ids = {row["interaction_id"] for row in package["ui_suggestions"]}
    assert "market.ask_nib_bell" not in ids
    assert "market.bluff_nib_bell" in ids
    assert "market.intimidate_nib_bell" in ids
    interaction_ids = {row["interaction_id"] for row in package["interactions"]}
    assert "market.ask_nib_bell" not in interaction_ids
    assert "market.bluff_nib_bell" in interaction_ids
    assert "market.intimidate_nib_bell" in interaction_ids

    # The corridor clue is established input from an earlier scene; Nib's existing
    # evidence resolver turns it into proof before the quest handoff.
    hero.quest_flags["disc_clue_sunken_corridor"] = True
    package_with_proof = build_scene_package(hero)
    assert package_with_proof is not None
    assert "market.press_brass_moon_token" in {
        row["interaction_id"] for row in package_with_proof["ui_suggestions"]
    }
    proof, _ = game.resolve_action(hero, "confront Nib with the broken-moon brass token", None)
    assert proof.state_changed
    assert hero.quest_flags["corridor_brass_moon_pressed_on_nib"]
    package_after_proof = build_scene_package(hero)
    assert package_after_proof is not None
    offered = next(
        row for row in package_after_proof["interactions"]
        if row["interaction_id"] == "market.ask_nib_bell"
    )
    assert offered["label"] == "Ask Nib to honor the proof"
    assert "No roll" in offered["outcomes_summary"]
    assert "market.ask_nib_bell" in {
        row["interaction_id"] for row in package_after_proof["ui_suggestions"]
    }
    bell, _ = game.resolve_action(hero, "ask Nib about the shrine bell", None)
    assert bell.state_changed
    assert "proof" in " ".join(bell.events).casefold()
    assert hero.quest_flags["bell_acquired"]
    assert [item.casefold() for item in hero.inventory].count("shrine bell") == 1
    assert len(rolls) == 1

    restored = CharacterState(**decode_character_state(encode_character_state(asdict(hero))))
    repeat_after_reload, _ = game.resolve_action(restored, "ask Nib about the shrine bell", None)
    assert not repeat_after_reload.state_changed
    assert [item.casefold() for item in restored.inventory].count("shrine bell") == 1
    remembered, _ = game.resolve_action(restored, "talk to Nib", None)
    assert "broken-moon token" in " ".join(remembered.events)


def test_explicit_intimidation_is_not_erased_by_known_proof(monkeypatch):
    game, hero = _market_hero()
    hero.quest_flags["corridor_brass_moon_pressed_on_nib"] = True
    rolls = _fixed_d20(monkeypatch, 1)

    result, _ = game.resolve_action(
        hero,
        "ask Nib about the shrine bell; threaten",
        None,
    )
    assert result.save_facts["skill"]["skill"] == "Intimidation"
    assert not result.save_facts["skill"]["success"]
    assert hero.quest_flags["nib_bell_intimidation_used"]
    assert not hero.quest_flags.get("bell_acquired")
    assert len(rolls) == 1


def test_failed_bluff_closes_ledger_bargain_but_keeps_ledger_and_other_routes(monkeypatch):
    game, hero = _market_hero()
    hero.quest_flags["bandit_shrine_evidence"] = True
    hero.inventory.append(LEDGER)
    _fixed_d20(monkeypatch, 1)

    result, _ = game.resolve_action(hero, "ask Nib about the shrine bell; bluff", None)
    assert result.save_facts["skill"]["skill"] == "Deception"
    assert not result.save_facts["skill"]["success"]
    assert hero.quest_flags["nib_bell_deception_used"]
    assert LEDGER in hero.inventory
    assert not hero.quest_flags.get(FLAG_NIB_LEDGER_BARGAIN_RESOLVED)
    assert not nib_ledger_bargain_eligible(hero)

    package = build_scene_package(hero)
    assert package is not None
    ids = {row["interaction_id"] for row in package["interactions"]}
    assert "market.confront_ledger" not in ids
    assert "market.ledger_trade_bell" not in ids
    assert "market.ask_nib_bell" in ids

    blocked, _ = game.resolve_action(hero, "confront Nib with the bandit ledger", None)
    assert not blocked.state_changed
    assert "lie" in " ".join(blocked.events).casefold()
    assert LEDGER in hero.inventory


def test_ledger_trade_gets_bell_once_and_removes_caldus_preparation():
    game, hero = _market_hero(class_key="rogue")
    hero.quest_flags["bandit_shrine_evidence"] = True
    hero.inventory.append(LEDGER)
    package = build_scene_package(hero)
    assert package is not None
    trade = next(
        row for row in package["interactions"]
        if row["interaction_id"] == "market.ledger_trade_bell"
    )
    assert "No roll" in trade["outcomes_summary"]
    assert "Bell Chorus" in trade["outcomes_summary"]

    result, _ = game.resolve_action(
        hero,
        "trade the Shrine goods ledger to Nib for the shrine bell",
        None,
    )
    assert result.state_changed
    assert FLAG_NIB_LEDGER_TRADED_FOR_BELL in hero.quest_flags
    assert hero.quest_flags[FLAG_NIB_LEDGER_TRADED_FOR_BELL]
    assert hero.quest_flags["bell_acquired"]
    assert LEDGER not in hero.inventory
    assert hero.inventory.count("Shrine bell") == 1
    assert "cannot study" in " ".join(result.events).casefold()
    assert not hero.quest_flags.get(FLAG_VAULT_BRIEFED_BANDITS)
    assert hero.quest_flags[FLAG_NIB_LEDGER_BARGAIN_RESOLVED]
    assert not nib_ledger_bargain_eligible(hero)

    restored = CharacterState(**decode_character_state(encode_character_state(asdict(hero))))
    reminder, _ = game.resolve_action(
        restored,
        "trade the Shrine goods ledger to Nib for the shrine bell",
        None,
    )
    assert not reminder.state_changed
    assert [item.casefold() for item in restored.inventory].count("shrine bell") == 1
    remembered, _ = game.resolve_action(restored, "talk to Nib", None)
    assert "kept the Shrine goods ledger" in " ".join(remembered.events)


def test_lite_understands_natural_english_and_czech_social_methods():
    _, hero = _market_hero()
    package = build_scene_package(hero)
    assert package is not None

    cases = (
        ("I persuade Nib to return the shrine bell", "market.ask_nib_bell", "Persuasion"),
        ("Zkusím Niba přesvědčit, aby vrátil chrámový zvon", "market.ask_nib_bell", "Persuasion"),
        ("I bluff Nib into giving back the shrine bell", "market.bluff_nib_bell", "Deception"),
        ("Zkusím Niba obelhat a získat chrámový zvon", "market.bluff_nib_bell", "Deception"),
        ("I threaten Nib over the stolen bell", "market.intimidate_nib_bell", "Intimidation"),
        ("Zastraším Niba kvůli ukradenému zvonu", "market.intimidate_nib_bell", "Intimidation"),
    )
    for text, interaction_id, ability in cases:
        proposal = lite_interpret(text, package, language="cs" if "Zkusím" in text or "Zastraším" in text else "en")
        assert proposal is not None, text
        assert proposal.interaction_id == interaction_id, text
        assert proposal.ability == ability, text
        assert not proposal.needs_clarification, text
