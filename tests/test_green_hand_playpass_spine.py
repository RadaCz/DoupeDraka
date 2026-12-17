"""Integrated Green Hand spine: scene chips → actions → reload → Soft Ledger."""

from __future__ import annotations

import random
from dataclasses import asdict

from app.db import decode_character_state, encode_character_state
from app.director.scene_package import build_scene_package
from app.engine.green_hand_arc import (
    FLAG_COURIER_MET,
    FLAG_QUEST_COMPLETE,
    FLAG_SOFT_LEDGER_READ,
    FLAG_TOLL_PAID,
    LANDING,
    SOFT_LEDGER,
)
from app.engine.equipment import load_character_state
from app.engine.service import GameEngine
from app.engine.srd_chapter_one_facts import FLAG_MC_HELPED_BANDIT


def _play_chip(game: GameEngine, hero, interaction_id: str, monster=None):
    package = build_scene_package(hero)
    assert package is not None, hero.location
    row = next(
        (ix for ix in package["interactions"] if ix["interaction_id"] == interaction_id),
        None,
    )
    assert row is not None, f"missing chip {interaction_id} at {hero.location}"
    return game.resolve_action(hero, row["suggested_action_text"], monster)


def test_green_hand_pay_path_through_soft_ledger_with_reload():
    game = GameEngine(random.Random(42))
    hero = game.create_character(1, "Pilgrim", "human", "rogue")
    hero.level = 3
    hero.gold = 25
    hero.location = "The Shrine of the Forgotten"
    hero.quest_flags = {
        "chapter_one_complete": True,
        "caldus_warden_victory_reported": True,
        "vault_unlocked": True,
        "bell_quest_complete": True,
        FLAG_MC_HELPED_BANDIT: True,
    }

    _play_chip(game, hero, "shrine.accept_green_hand_toll")
    game.resolve_action(hero, "travel to The Goblin Market", None)
    pkg = build_scene_package(hero)
    assert any(ix["interaction_id"] == "market.travel_moonbroken_landing" for ix in pkg["interactions"])
    _play_chip(game, hero, "market.travel_moonbroken_landing")
    assert hero.location == LANDING

    _play_chip(game, hero, "landing.ask_toll_price")
    assert hero.gold == 25
    _play_chip(game, hero, "landing.pay_toll")
    assert hero.quest_flags.get(FLAG_TOLL_PAID)
    assert hero.quest_flags.get(FLAG_QUEST_COMPLETE)

    restored = load_character_state(
        decode_character_state(encode_character_state(asdict(hero)))
    )
    assert restored.quest_flags.get(FLAG_TOLL_PAID)
    assert restored.location == LANDING

    game.resolve_action(restored, "travel to The Goblin Market", None)
    _play_chip(game, restored, "market.green_hand_courier")
    assert restored.quest_flags.get(FLAG_COURIER_MET)

    _play_chip(game, restored, "market.travel_soft_ledger_cut")
    assert restored.location == SOFT_LEDGER
    _play_chip(game, restored, "soft_ledger.read")
    assert restored.quest_flags.get(FLAG_SOFT_LEDGER_READ)
