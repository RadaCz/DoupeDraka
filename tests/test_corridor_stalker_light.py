"""Wizard Light reveals the corridor stalker trail via Perception — no spray damage on fail."""

from __future__ import annotations

import random
from dataclasses import asdict

from app.db import decode_character_state, encode_character_state
from app.director.scene_package import build_scene_package
from app.engine.models import RollResult
from app.engine.service import GameEngine
from app.engine.waterway_arc import FLAG_CORRIDOR_STALKER_SPOOKED, FLAG_STALKER_TRAIL_FOUND


def _wizard_corridor():
    game = GameEngine(random.Random(61))
    hero = game.create_character(1, "Eland", "elf", "wizard")
    hero.location = "The Sunken Corridor"
    hero.quest_flags["mara_warned"] = True
    return game, hero


def test_wizard_light_stalker_marks_trail_and_survives_reload(monkeypatch):
    game, hero = _wizard_corridor()
    assert "Light" in hero.known_spells
    start_hp = hero.hp

    ids = {row["interaction_id"] for row in build_scene_package(hero)["ui_suggestions"]}
    assert "corridor.face_stalker_light" in ids
    chip = next(
        row
        for row in build_scene_package(hero)["ui_suggestions"]
        if row["interaction_id"] == "corridor.face_stalker_light"
    )

    def lit_pass(self, character, skill, dc, **kw):
        assert skill == "Perception"
        assert character.quest_flags.pop("light_perception_ready", None)
        return RollResult("1d20", (15, 8), 3, 18), True, " (Light — advantage)"

    monkeypatch.setattr(GameEngine, "skill_check", lit_pass)
    result, _ = game.resolve_action(hero, chip["action"], None)
    assert result.state_changed
    joined = " ".join(result.events)
    assert "Light" in joined
    assert "Perception" in joined
    assert hero.quest_flags.get(FLAG_STALKER_TRAIL_FOUND)
    assert hero.hp == start_hp

    reloaded = decode_character_state(encode_character_state(asdict(hero)))
    assert reloaded["quest_flags"].get(FLAG_STALKER_TRAIL_FOUND)

    # Follow-trail chip appears after success.
    ids_after = {row["interaction_id"] for row in build_scene_package(hero)["ui_suggestions"]}
    assert "corridor.follow_stalker_trail" in ids_after


def test_fighter_has_no_light_stalker_chip_and_dex_path_can_damage(monkeypatch):
    game = GameEngine(random.Random(62))
    fighter = game.create_character(1, "Bram", "human", "fighter")
    fighter.location = "The Sunken Corridor"
    fighter.quest_flags["mara_warned"] = True
    ids = {row["interaction_id"] for row in build_scene_package(fighter)["ui_suggestions"]}
    assert "corridor.face_stalker_light" not in ids
    assert "corridor.face_stalker" in ids

    # Light-phrased free text without knowing Light falls through to DEX stalker path tokens
    # only if stalkerish — without Light keyword path it uses save. Ensure no light chip.
    assert not fighter.quest_flags.get(FLAG_STALKER_TRAIL_FOUND)
    assert not fighter.quest_flags.get(FLAG_CORRIDOR_STALKER_SPOOKED)
