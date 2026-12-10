"""Cleric Guidance is a real cellar panel approach — quiet open with +1d4, not fighter noise."""

from __future__ import annotations

import random
from dataclasses import asdict

from app.db import decode_character_state, encode_character_state
from app.director.scene_package import build_scene_package
from app.engine.cellar_passage import FLAG_NOISE, FLAG_OPENED
from app.engine.service import GameEngine


def _queue(values: list[int]):
    pending = list(values)

    def randint(_low: int, _high: int) -> int:
        if not pending:
            raise AssertionError("dice queue ran out")
        return pending.pop(0)

    return randint


def test_cleric_guidance_chip_opens_quietly_and_survives_reload():
    game = GameEngine(random.Random(21))
    cleric = game.create_character(1, "Iona", "human", "cleric")
    cleric.location = "The Whispering Cellar"
    cleric.quest_flags["cellar_panel_marked"] = True
    assert "Guidance" in (cleric.prepared_spells or cleric.known_spells)

    ids = {row["interaction_id"] for row in build_scene_package(cleric)["ui_suggestions"]}
    assert "cellar.panel_guidance" in ids
    assert "cellar.panel_mage_hand" not in ids
    chip = next(
        row
        for row in build_scene_package(cleric)["ui_suggestions"]
        if row["interaction_id"] == "cellar.panel_guidance"
    )
    assert chip["action"] == "open the panel with Guidance"

    # Guidance d4 then Dexterity d20 — consume_guidance adds the rolled bonus.
    game.rng.randint = _queue([3, 14])
    result, _ = game.resolve_action(cleric, chip["action"], None)
    assert result.state_changed
    joined = " ".join(result.events)
    assert "Guidance" in joined
    assert "Guidance +" in joined
    assert cleric.quest_flags.get(FLAG_OPENED)
    assert not cleric.quest_flags.get(FLAG_NOISE)
    assert cleric.concentration_effect in ("", None) or not cleric.concentration_effect

    reloaded = decode_character_state(encode_character_state(asdict(cleric)))
    assert reloaded["quest_flags"].get(FLAG_OPENED)
    assert not reloaded["quest_flags"].get(FLAG_NOISE)


def test_fighter_has_no_guidance_chip_and_cannot_fake_it():
    game = GameEngine(random.Random(22))
    fighter = game.create_character(1, "Bram", "human", "fighter")
    fighter.location = "The Whispering Cellar"
    fighter.quest_flags["cellar_panel_marked"] = True
    ids = {row["interaction_id"] for row in build_scene_package(fighter)["ui_suggestions"]}
    assert "cellar.panel_guidance" not in ids

    result, _ = game.resolve_action(fighter, "open the panel with Guidance", None)
    assert not fighter.quest_flags.get(FLAG_OPENED)
    assert not fighter.quest_flags.get(FLAG_NOISE)
    assert result is None or not result.state_changed or "Guidance" not in " ".join(result.events)
