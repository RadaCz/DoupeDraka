"""Post–Echo silt-heart pulse at the Underground River."""

from __future__ import annotations

import random

from app.director.scene_package import build_scene_package
from app.engine.river_brass_scavenge import FLAG_RIVER_COMPLETE, FLAG_RIVER_KNOWN, RIVER, persuade_river_dc
from app.engine.service import GameEngine
from app.engine.silt_heart_echo import (
    FLAG_MEMORY,
    FLAG_QUIET,
    FLAG_SETTLED,
    silt_heart_echo_eligible,
)


def _post_echo_river_hero(game: GameEngine):
    hero = game.create_character(1, "Pulse", "human", "cleric")
    hero.level = 4
    hero.hp = 32
    hero.max_hp = 32
    hero.location = RIVER
    hero.inventory = ["Echo warning charm"]
    hero.quest_flags = {
        "chapter_one_complete": True,
        "green_hand_campaign_complete": True,
        "echo_ward_complete": True,
        "echo_ward_bound": True,
        "waterway_silt_heart_named": True,
        FLAG_RIVER_KNOWN: True,
        FLAG_RIVER_COMPLETE: True,
    }
    return hero


def test_silt_heart_echo_eligible_after_echo():
    flags = {
        "echo_ward_complete": True,
        "waterway_silt_heart_named": True,
        FLAG_RIVER_KNOWN: True,
        FLAG_RIVER_COMPLETE: True,
    }
    assert silt_heart_echo_eligible(flags)
    flags[FLAG_SETTLED] = True
    assert not silt_heart_echo_eligible(flags)


def test_bound_listen_settles_silt_heart_echo():
    game = GameEngine(random.Random(2))
    hero = _post_echo_river_hero(game)
    game.skill_check = lambda character, skill, dc: (
        type("R", (), {"total": 20, "natural": 18, "modifier": 5})(),
        True,
        "",
    )
    result, monster = game.resolve_action(hero, "listen to the silt-heart pulse", None)
    assert monster is None
    assert result.state_changed
    assert hero.quest_flags.get(FLAG_SETTLED)
    assert hero.quest_flags.get(FLAG_MEMORY)
    joined = " ".join(result.events).casefold()
    assert "silt-heart" in joined or "memory" in joined or "bound" in joined


def test_silence_path_uses_stealth():
    game = GameEngine(random.Random(4))
    hero = _post_echo_river_hero(game)
    hero.inventory = ["Muted brass dust"]
    hero.quest_flags.pop("echo_ward_bound", None)
    hero.quest_flags["echo_ward_silenced"] = True
    hero.quest_flags["muted_brass_stealth_ready"] = True
    checks: list[str] = []

    def _check(character, skill, dc):
        checks.append(skill)
        return (
            type("R", (), {"total": 18, "natural": 15, "modifier": 3})(),
            True,
            "",
        )

    game.skill_check = _check
    result, _ = game.resolve_action(hero, "listen to the silt-heart pulse", None)
    assert result.state_changed
    assert "Stealth" in checks
    assert hero.quest_flags.get(FLAG_QUIET)


def test_scene_package_offers_listen_chip():
    game = GameEngine(random.Random(1))
    hero = _post_echo_river_hero(game)
    pkg = build_scene_package(hero)
    assert pkg is not None
    ids = {ix.get("interaction_id") for ix in (pkg.get("interactions") or [])}
    assert "river.listen_silt_heart_echo" in ids


def test_silt_heart_echo_resolves_via_explore_path():
    """Chip-bound ``explore`` intent must not fall through to generic survey."""
    game = GameEngine(random.Random(7))
    hero = _post_echo_river_hero(game)
    hero.quest_flags.pop("echo_ward_bound", None)
    hero.quest_flags["echo_ward_silenced"] = True
    game.skill_check = lambda character, skill, dc: (
        type("R", (), {"total": 17, "natural": 14, "modifier": 3})(),
        True,
        "",
    )
    result, monster = game._explore(hero, "listen to the silt-heart pulse")
    assert monster is None
    assert result.state_changed
    assert hero.quest_flags.get(FLAG_QUIET)


def test_echo_bound_softens_river_persuasion_after_silt_named():
    flags = {
        "echo_ward_complete": True,
        "waterway_silt_heart_named": True,
        "echo_ward_bound": True,
    }
    base = persuade_river_dc({})
    bound = persuade_river_dc(flags)
    assert bound < base