"""Cleric Guidance helps balance the Underground River ferry chain."""

from __future__ import annotations

import random
from dataclasses import asdict

from app.db import decode_character_state, encode_character_state
from app.director.scene_package import build_scene_package
from app.engine.discoveries import clue_flag, location_slug
from app.engine.models import RollResult
from app.engine.service import GameEngine
from app.engine.waterway_arc import FLAG_RIVER_ACROBATICS_CROSSED


def test_cleric_guidance_river_balance_opens_crossing_and_survives_reload(monkeypatch):
    game = GameEngine(random.Random(51))
    hero = game.create_character(1, "Iona", "human", "cleric")
    hero.location = "The Underground River"
    slug = location_slug("The Underground River")
    hero.quest_flags[clue_flag(slug)] = True

    ids = {row["interaction_id"] for row in build_scene_package(hero)["ui_suggestions"]}
    assert "river.balance_chain_guidance" in ids
    chip = next(
        row
        for row in build_scene_package(hero)["ui_suggestions"]
        if row["interaction_id"] == "river.balance_chain_guidance"
    )

    def guided_pass(self, character, skill, dc, **kw):
        assert skill == "Acrobatics"
        assert character.concentration_effect == "guidance"
        from app.engine.concentration import consume_guidance_bonus

        bonus, note = consume_guidance_bonus(character)
        assert bonus > 0
        return RollResult("1d20", (11,), 1 + bonus, 12 + bonus), True, note

    monkeypatch.setattr(GameEngine, "skill_check", guided_pass)
    game.rng.randint = lambda _a, _b: 4

    result, _ = game.resolve_action(hero, chip["action"], None)
    assert result.state_changed
    joined = " ".join(result.events)
    assert "Guidance" in joined
    assert "Acrobatics" in joined
    assert hero.quest_flags.get(FLAG_RIVER_ACROBATICS_CROSSED)

    reloaded = decode_character_state(encode_character_state(asdict(hero)))
    assert reloaded["quest_flags"].get(FLAG_RIVER_ACROBATICS_CROSSED)


def test_fighter_has_no_river_balance_guidance_chip():
    game = GameEngine(random.Random(52))
    fighter = game.create_character(1, "Bram", "human", "fighter")
    fighter.location = "The Underground River"
    slug = location_slug("The Underground River")
    fighter.quest_flags[clue_flag(slug)] = True
    ids = {row["interaction_id"] for row in build_scene_package(fighter)["ui_suggestions"]}
    assert "river.balance_chain_guidance" not in ids
    assert "river.balance_chain" in ids
