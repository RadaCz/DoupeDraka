"""P1-4 — explore → combat → flee/win → ScenePackage + quest chips + reload."""

from __future__ import annotations

from dataclasses import asdict
import random

from app.db import decode_character_state, encode_character_state
from app.director.scene_package import build_scene_package
from app.engine.combat_continuity import (
    FLAG_POST_COMBAT_FLED,
    POST_COMBAT_FLED_FACT,
    POST_COMBAT_RISK_SUMMARY,
    POST_COMBAT_WON_FACT,
)
from app.engine.equipment import load_character_state
from app.engine.models import RollResult
from app.engine.service import ENCOUNTER_TRIGGER, GameEngine


def _safe_roll(total: int):
    def _roll(dice, modifier=0, critical=False):
        return RollResult(dice, (total,), modifier, total + modifier)

    return _roll


def _restore_engine_roll(game: GameEngine) -> None:
    game.roll = GameEngine(random.Random(0)).roll.__get__(game, GameEngine)


def _accept_bell_quest(game: GameEngine, hero) -> None:
    hero.location = "The Shrine of the Forgotten"
    result, _ = game.resolve_action(hero, "talk to Caldus about the shrine bell", None)
    assert result.state_changed
    assert hero.quest_flags.get("bell_quest_accepted")


def _enter_cellar_encounter(game: GameEngine, hero):
    hero.location = "The Whispering Cellar"
    hero.quest_flags["cellar_panel_marked"] = True
    game.roll = _safe_roll(ENCOUNTER_TRIGGER)
    result, monster = game.resolve_action(hero, "explore", None)
    assert monster and hero.in_combat
    _restore_engine_roll(game)
    return result, monster


def _ui_ids(pkg: dict) -> set[str]:
    return {row["interaction_id"] for row in pkg["ui_suggestions"]}


def test_flee_surfaces_scene_continuity_quest_chips_and_reload():
    game = GameEngine(random.Random(11))
    hero = game.create_character(9101, "Flee Continuity", "human", "rogue")
    _accept_bell_quest(game, hero)
    _, monster = _enter_cellar_encounter(game, hero)

    hero.hp = max(1, hero.max_hp // 2)
    game.rng.randint = lambda a, b: 20 if a == 1 and b == 20 else 5
    flee, after = game.resolve_action(hero, "flee", monster)
    assert after is None
    assert not hero.in_combat
    assert hero.exploration_cooldown == 1
    assert hero.quest_flags.get(FLAG_POST_COMBAT_FLED)
    joined = " ".join(flee.events).casefold()
    assert "break away" in joined or "escape" in joined
    assert "short rest" in joined
    assert "catch your breath" not in joined

    pkg = build_scene_package(hero)
    assert pkg is not None
    facts = " ".join(pkg["description_facts"])
    assert POST_COMBAT_FLED_FACT in pkg["description_facts"]
    assert "catch your breath" not in facts.casefold()
    assert any(r.get("risk_id") == "post_combat_breath" for r in pkg["risks"])
    assert any(POST_COMBAT_RISK_SUMMARY in r.get("summary", "") for r in pkg["risks"])
    ids = _ui_ids(pkg)
    assert "rest.short" in ids
    assert "explore.survey" in ids
    assert "cellar.panel_force" in ids or "cellar.inspect_panel" in ids
    assert pkg["quest_context"]["completed_flags"]
    assert "bell_quest_accepted" in pkg["quest_context"]["completed_flags"]

    payload = encode_character_state(asdict(hero))
    restored = load_character_state(decode_character_state(payload))
    assert not restored.in_combat
    assert restored.exploration_cooldown == 1
    assert restored.quest_flags.get("bell_quest_accepted")
    assert restored.quest_flags.get(FLAG_POST_COMBAT_FLED)
    restored_pkg = build_scene_package(restored)
    assert POST_COMBAT_FLED_FACT in restored_pkg["description_facts"]
    assert "bell_quest_accepted" in restored_pkg["quest_context"]["completed_flags"]
    assert "rest.short" in _ui_ids(restored_pkg)

    # Cooldown tick clears the fled echo without inventing healing prose.
    cooled, _ = game.resolve_action(restored, "explore", None)
    assert "searching again so soon" in cooled.events[0].casefold()
    assert restored.exploration_cooldown == 0
    assert not restored.quest_flags.get(FLAG_POST_COMBAT_FLED)
    cooled_pkg = build_scene_package(restored)
    assert POST_COMBAT_FLED_FACT not in cooled_pkg["description_facts"]
    assert not any(r.get("risk_id") == "post_combat_breath" for r in cooled_pkg["risks"])


def test_travel_clears_post_combat_survey_echo():
    game = GameEngine(random.Random(17))
    hero = game.create_character(9103, "Travel Clears Breath", "human", "rogue")
    _accept_bell_quest(game, hero)
    _, monster = _enter_cellar_encounter(game, hero)
    hero.hp = max(1, hero.max_hp // 2)
    game.rng.randint = lambda a, b: 20 if a == 1 and b == 20 else 5
    game.resolve_action(hero, "attack", monster)
    assert hero.exploration_cooldown == 1

    hero.location = "The Whispering Cellar"
    travel, _ = game.resolve_action(hero, "travel to The Sunken Corridor", None)
    assert travel.state_changed
    assert hero.location == "The Sunken Corridor"
    assert hero.exploration_cooldown == 0
    pkg = build_scene_package(hero)
    assert POST_COMBAT_WON_FACT not in pkg["description_facts"]
    assert not any(r.get("risk_id") == "post_combat_breath" for r in pkg["risks"])


def test_win_surfaces_scene_continuity_and_reload():
    game = GameEngine(random.Random(13))
    hero = game.create_character(9102, "Win Continuity", "human", "fighter")
    _accept_bell_quest(game, hero)
    _, monster = _enter_cellar_encounter(game, hero)

    hero.hp = max(1, hero.max_hp // 2)
    monster.hp = 1
    game.rng.randint = lambda a, b: 20 if a == 1 and b == 20 else 5
    win, after = game.resolve_action(hero, "attack", monster)
    assert after is None
    assert not hero.in_combat
    assert hero.exploration_cooldown == 1
    assert not hero.quest_flags.get(FLAG_POST_COMBAT_FLED)
    joined = " ".join(win.events).casefold()
    assert "defeated" in joined
    assert "short rest" in joined

    pkg = build_scene_package(hero)
    assert POST_COMBAT_WON_FACT in pkg["description_facts"]
    assert any(r.get("risk_id") == "post_combat_breath" for r in pkg["risks"])
    ids = _ui_ids(pkg)
    assert "rest.short" in ids
    assert "explore.survey" in ids
    assert "bell_quest_accepted" in pkg["quest_context"]["completed_flags"]

    payload = encode_character_state(asdict(hero))
    restored = load_character_state(decode_character_state(payload))
    restored_pkg = build_scene_package(restored)
    assert POST_COMBAT_WON_FACT in restored_pkg["description_facts"]
    assert restored.quest_flags.get("bell_quest_accepted")
    assert "rest.short" in _ui_ids(restored_pkg)
