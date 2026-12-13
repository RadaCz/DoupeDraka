"""Cleric Guidance helps secure the Underground River ferry — Mara remembers the crossing."""

from __future__ import annotations

import random
from dataclasses import asdict

from app.db import decode_character_state, encode_character_state
from app.director.scene_package import build_scene_package
from app.engine.discoveries import FLAG_RIVER_CHAIN_SECURED, clue_flag, location_slug
from app.engine.models import RollResult
from app.engine.service import GameEngine


def _cleric_at_river(**flags):
    game = GameEngine(random.Random(41))
    hero = game.create_character(1, "Iona", "human", "cleric")
    hero.location = "The Underground River"
    slug = location_slug("The Underground River")
    hero.quest_flags[clue_flag(slug)] = True
    hero.quest_flags.update(flags)
    return game, hero


def test_cleric_guidance_river_secure_chip_opens_crossing_and_survives_reload(monkeypatch):
    game, hero = _cleric_at_river()
    assert "Guidance" in (hero.prepared_spells or hero.known_spells)

    ids = {row["interaction_id"] for row in build_scene_package(hero)["ui_suggestions"]}
    assert "river.secure_chain_guidance" in ids
    chip = next(
        row
        for row in build_scene_package(hero)["ui_suggestions"]
        if row["interaction_id"] == "river.secure_chain_guidance"
    )
    assert chip["action"] == "secure the ferry chain with Guidance"

    def guided_pass(self, character, skill, dc, **kw):
        assert skill == "Athletics"
        assert character.concentration_effect == "guidance"
        from app.engine.concentration import consume_guidance_bonus

        bonus, note = consume_guidance_bonus(character)
        assert bonus > 0
        return RollResult("1d20", (12,), 2 + bonus, 14 + bonus), True, note

    monkeypatch.setattr(GameEngine, "skill_check", guided_pass)
    # Still need the Guidance d4 when casting inside the resolver.
    game.rng.randint = lambda _a, _b: 3

    result, _ = game.resolve_action(hero, chip["action"], None)
    assert result.state_changed
    joined = " ".join(result.events)
    assert "Guidance" in joined
    assert hero.quest_flags.get(FLAG_RIVER_CHAIN_SECURED)
    assert not hero.concentration_effect

    reloaded = decode_character_state(encode_character_state(asdict(hero)))
    assert reloaded["quest_flags"].get(FLAG_RIVER_CHAIN_SECURED)

    # Mara remembers the secured crossing after return travel.
    hero.location = "The Sunken Corridor"
    hero.visited_locations = ["The Underground River", "The Sunken Corridor"]
    talk, _ = game.resolve_action(hero, "talk to Mara", None)
    assert talk is not None
    mara_text = " ".join(talk.events).casefold()
    assert "chain" in mara_text or "crossing" in mara_text or "ferry" in mara_text or "crypt" in mara_text


def test_fighter_has_no_river_guidance_chip():
    game = GameEngine(random.Random(42))
    fighter = game.create_character(1, "Bram", "human", "fighter")
    fighter.location = "The Underground River"
    slug = location_slug("The Underground River")
    fighter.quest_flags[clue_flag(slug)] = True
    ids = {row["interaction_id"] for row in build_scene_package(fighter)["ui_suggestions"]}
    assert "river.secure_chain_guidance" not in ids
    assert "river.secure_chain" in ids


def test_unknown_guidance_rejects_both_river_methods_without_rolling(monkeypatch):
    from app.engine.discoveries import try_river_chain_secure
    from app.engine.waterway_arc import try_river_acrobatics_cross

    game = GameEngine(random.Random(53))
    hero = game.create_character(1, "Bram", "human", "fighter")
    hero.location = "The Underground River"
    hero.quest_flags[clue_flag(location_slug(hero.location))] = True
    hero.known_spells = []
    hero.prepared_spells = []
    before = asdict(hero)

    def unexpected_roll(*args, **kwargs):
        raise AssertionError("Unavailable Guidance must not roll dice")

    monkeypatch.setattr(GameEngine, "skill_check", unexpected_roll)
    monkeypatch.setattr(GameEngine, "roll", unexpected_roll)
    for handler, action in (
        (try_river_chain_secure, "secure the ferry chain with Guidance"),
        (try_river_acrobatics_cross, "balance along the chain with Guidance"),
    ):
        result = handler(game, hero, action)
        assert result is not None
        assert not result.state_changed
        assert not result.costs_adventure_mana
        assert "do not know Guidance" in result.events[0]
        assert asdict(hero) == before
