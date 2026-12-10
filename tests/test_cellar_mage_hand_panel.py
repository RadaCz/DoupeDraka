"""Wizard Mage Hand is a real cellar panel approach — quiet open vs fighter force noise."""

from __future__ import annotations

import random
from dataclasses import asdict

from app.db import decode_character_state, encode_character_state
from app.director.scene_package import build_scene_package
from app.engine.cellar_passage import FLAG_NOISE, FLAG_OPENED
from app.engine.models import RollResult
from app.engine.service import GameEngine


def _queue(values: list[int]):
    pending = list(values)

    def randint(_low: int, _high: int) -> int:
        if not pending:
            raise AssertionError("dice queue ran out")
        return pending.pop(0)

    return randint


def test_wizard_mage_hand_chip_opens_quietly_and_survives_reload():
    game = GameEngine(random.Random(11))
    wizard = game.create_character(1, "Eland", "elf", "wizard")
    wizard.location = "The Whispering Cellar"
    wizard.quest_flags["cellar_panel_marked"] = True
    assert "Mage Hand" in wizard.known_spells

    ids = {row["interaction_id"] for row in build_scene_package(wizard)["ui_suggestions"]}
    assert "cellar.panel_mage_hand" in ids
    chip = next(
        row
        for row in build_scene_package(wizard)["ui_suggestions"]
        if row["interaction_id"] == "cellar.panel_mage_hand"
    )
    assert chip["action"] == "open the panel with Mage Hand"

    # Advantage keeps the high die; journal must name Mage Hand.
    game.rng.randint = _queue([2, 18])
    result, _ = game.resolve_action(wizard, chip["action"], None)
    assert result.state_changed
    joined = " ".join(result.events)
    assert "Mage Hand" in joined
    assert "advantage" in joined.casefold()
    assert wizard.quest_flags.get(FLAG_OPENED)
    assert not wizard.quest_flags.get(FLAG_NOISE)
    assert "mage_hand_ready" not in wizard.quest_flags

    reloaded = decode_character_state(encode_character_state(asdict(wizard)))
    assert reloaded["quest_flags"].get(FLAG_OPENED)
    assert not reloaded["quest_flags"].get(FLAG_NOISE)


def test_fighter_force_still_raises_noise_without_mage_hand_chip(monkeypatch):
    game = GameEngine(random.Random(12))
    fighter = game.create_character(1, "Bram", "human", "fighter")
    fighter.location = "The Whispering Cellar"
    fighter.quest_flags["cellar_panel_marked"] = True
    ids = {row["interaction_id"] for row in build_scene_package(fighter)["ui_suggestions"]}
    assert "cellar.panel_mage_hand" not in ids
    assert "cellar.panel_force" in ids

    def always_pass(self, character, skill, dc, **kw):
        return RollResult("1d20", (18,), 5, 23), True, ""

    monkeypatch.setattr(GameEngine, "skill_check", always_pass)
    result, _ = game.resolve_action(fighter, "force open the stone panel", None)
    assert result.state_changed
    assert fighter.quest_flags.get(FLAG_OPENED)
    assert fighter.quest_flags.get(FLAG_NOISE)
