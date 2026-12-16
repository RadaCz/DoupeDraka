"""Cleric Guidance helps secure the Underground River ferry — Mara remembers the crossing."""

from __future__ import annotations

import random
from dataclasses import asdict

from app.db import decode_character_state, encode_character_state
from app.director.scene_package import build_scene_package
from app.engine.discoveries import (
    FLAG_RIVER_CHAIN_GUIDANCE_RETRY_USED,
    FLAG_RIVER_CHAIN_SECURED,
    FLAG_RIVER_CHAIN_SLIPPED,
    clue_flag,
    location_slug,
    try_river_chain_secure,
)
from app.engine.equipment import load_character_state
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


def test_scene_risk_does_not_offer_retry_when_guidance_is_already_active():
    from app.engine.concentration import EFFECT_GUIDANCE, start_concentration

    _, hero = _cleric_at_river()
    start_concentration(
        hero,
        spell_name="Guidance",
        effect=EFFECT_GUIDANCE,
        bless_roll=2,
    )

    package = build_scene_package(hero)
    secure = next(
        row
        for row in package["interactions"]
        if row["interaction_id"] == "river.secure_chain"
    )
    river_risk = next(
        row["summary"] for row in package["risks"] if row["risk_id"] == "river_chain_slip"
    )
    assert "miss with active Guidance" in secure["outcomes_summary"]
    assert "this Athletics attempt is spent" in secure["outcomes_summary"]
    assert "active Guidance" in river_risk
    assert "approach is spent" in river_risk
    assert "one retry with Guidance remains" not in river_risk


def test_unassisted_miss_allows_one_guided_retry_and_persists_spent_approach(monkeypatch):
    game, hero = _cleric_at_river()
    slots_before = dict(hero.spell_slots)
    calls = 0

    def fail_athletics(character, skill, _dc, **_kwargs):
        nonlocal calls
        calls += 1
        assert skill == "Athletics"
        if character.concentration_effect == "guidance":
            from app.engine.concentration import consume_guidance_bonus

            bonus, note = consume_guidance_bonus(character)
            assert bonus > 0
            return RollResult("1d20", (1,), bonus, 1 + bonus), False, note
        return RollResult("1d20", (1,), 0, 1), False, ""

    game.skill_check = fail_athletics
    game.rng.randint = lambda _a, _b: 2
    first = try_river_chain_secure(game, hero, "secure the ferry chain")
    assert first and first.state_changed
    assert not first.costs_adventure_mana
    assert hero.quest_flags.get(FLAG_RIVER_CHAIN_SLIPPED)
    assert not hero.quest_flags.get(FLAG_RIVER_CHAIN_GUIDANCE_RETRY_USED)
    assert calls == 1

    first_miss_ids = {
        row["interaction_id"] for row in build_scene_package(hero)["interactions"]
    }
    assert "river.secure_chain" not in first_miss_ids
    assert "river.secure_chain_guidance" in first_miss_ids
    assert "river.balance_chain" in first_miss_ids
    guided_summary = next(
        row["outcomes_summary"]
        for row in build_scene_package(hero)["interactions"]
        if row["interaction_id"] == "river.secure_chain_guidance"
    )
    assert "One retry with Guidance remains" in guided_summary
    assert "miss spends Athletics" in guided_summary

    def no_more_athletics(*_args, **_kwargs):
        raise AssertionError("Only the one guided retry may roll Athletics again")

    game.skill_check = no_more_athletics
    bare_repeat = try_river_chain_secure(game, hero, "secure the ferry chain")
    assert bare_repeat and not bare_repeat.state_changed
    assert "Use Guidance once" in bare_repeat.events[0]
    assert not hero.quest_flags.get(FLAG_RIVER_CHAIN_GUIDANCE_RETRY_USED)

    game.skill_check = fail_athletics
    guided = try_river_chain_secure(game, hero, "secure the ferry chain with Guidance")
    assert guided and guided.state_changed
    assert not guided.costs_adventure_mana
    assert hero.quest_flags.get(FLAG_RIVER_CHAIN_GUIDANCE_RETRY_USED)
    assert not hero.quest_flags.get(FLAG_RIVER_CHAIN_SECURED)
    assert hero.hp == hero.max_hp
    assert hero.spell_slots == slots_before
    assert not hero.concentration_effect
    assert "This Athletics approach is spent." in guided.events[-1]
    assert calls == 2

    restored = load_character_state(
        decode_character_state(encode_character_state(asdict(hero)))
    )
    restored_ids = {
        row["interaction_id"] for row in build_scene_package(restored)["interactions"]
    }
    assert restored.quest_flags.get(FLAG_RIVER_CHAIN_GUIDANCE_RETRY_USED)
    assert "river.secure_chain" not in restored_ids
    assert "river.secure_chain_guidance" not in restored_ids
    assert "river.balance_chain" in restored_ids

    repeated_after_reload = try_river_chain_secure(
        game, restored, "secure the ferry chain with Guidance"
    )
    assert repeated_after_reload and not repeated_after_reload.state_changed
    assert "The Athletics approach is spent." in repeated_after_reload.events[0]


def test_one_guided_retry_can_secure_the_crossing(monkeypatch):
    game, hero = _cleric_at_river()
    slots_before = dict(hero.spell_slots)

    def miss_then_pass(character, skill, _dc, **_kwargs):
        assert skill == "Athletics"
        if character.concentration_effect == "guidance":
            from app.engine.concentration import consume_guidance_bonus

            bonus, note = consume_guidance_bonus(character)
            assert bonus > 0
            return RollResult("1d20", (12,), 3 + bonus, 15 + bonus), True, note
        return RollResult("1d20", (1,), 0, 1), False, ""

    game.skill_check = miss_then_pass
    game.rng.randint = lambda _a, _b: 2
    first = try_river_chain_secure(game, hero, "secure the ferry chain")
    assert first and first.state_changed
    assert hero.quest_flags.get(FLAG_RIVER_CHAIN_SLIPPED)
    retry = try_river_chain_secure(
        game, hero, "secure the ferry chain with Guidance"
    )
    assert retry and retry.state_changed
    assert hero.quest_flags.get(FLAG_RIVER_CHAIN_GUIDANCE_RETRY_USED)
    assert hero.quest_flags.get(FLAG_RIVER_CHAIN_SECURED)
    assert hero.spell_slots == slots_before
    assert any("safer path" in event for event in retry.events)

    restored = load_character_state(
        decode_character_state(encode_character_state(asdict(hero)))
    )
    assert restored.quest_flags.get(FLAG_RIVER_CHAIN_SECURED)
    assert restored.quest_flags.get(FLAG_RIVER_CHAIN_GUIDANCE_RETRY_USED)
    assert "river.travel_crypt" in {
        row["interaction_id"] for row in build_scene_package(restored)["interactions"]
    }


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
