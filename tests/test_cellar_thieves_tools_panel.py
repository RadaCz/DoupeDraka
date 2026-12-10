"""Rogue thieves' tools are a real cellar panel approach — Sleight of Hand quiet open."""

from __future__ import annotations

import random
from dataclasses import asdict

from app.db import decode_character_state, encode_character_state
from app.director.scene_package import build_scene_package
from app.engine.cellar_passage import FLAG_NOISE, FLAG_OPENED
from app.engine.models import RollResult
from app.engine.service import GameEngine


def test_rogue_thieves_tools_chip_opens_quietly_and_survives_reload(monkeypatch):
    game = GameEngine(random.Random(31))
    rogue = game.create_character(1, "Nix", "halfling", "rogue")
    rogue.location = "The Whispering Cellar"
    rogue.quest_flags["cellar_panel_marked"] = True
    assert any("thieves" in item.casefold() for item in rogue.inventory)

    ids = {row["interaction_id"] for row in build_scene_package(rogue)["ui_suggestions"]}
    assert "cellar.panel_thieves_tools" in ids
    chip = next(
        row
        for row in build_scene_package(rogue)["ui_suggestions"]
        if row["interaction_id"] == "cellar.panel_thieves_tools"
    )
    assert "thieves' tools" in chip["action"]

    def always_pass(self, character, skill, dc, **kw):
        assert skill == "Sleight of Hand"
        return RollResult("1d20", (16,), 3, 19), True, ""

    monkeypatch.setattr(GameEngine, "skill_check", always_pass)
    result, _ = game.resolve_action(rogue, chip["action"], None)
    assert result.state_changed
    joined = " ".join(result.events)
    assert "Sleight of Hand" in joined
    assert "thieves" in joined.casefold()
    assert rogue.quest_flags.get(FLAG_OPENED)
    assert not rogue.quest_flags.get(FLAG_NOISE)

    reloaded = decode_character_state(encode_character_state(asdict(rogue)))
    assert reloaded["quest_flags"].get(FLAG_OPENED)
    assert not reloaded["quest_flags"].get(FLAG_NOISE)


def test_fighter_without_tools_has_no_thieves_tools_chip():
    game = GameEngine(random.Random(32))
    fighter = game.create_character(1, "Bram", "human", "fighter")
    fighter.location = "The Whispering Cellar"
    fighter.quest_flags["cellar_panel_marked"] = True
    assert not any("thieves" in item.casefold() for item in fighter.inventory)
    ids = {row["interaction_id"] for row in build_scene_package(fighter)["ui_suggestions"]}
    assert "cellar.panel_thieves_tools" not in ids
    result, _ = game.resolve_action(fighter, "pick the panel with thieves' tools", None)
    assert not fighter.quest_flags.get(FLAG_OPENED)
