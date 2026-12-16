"""Ask Nib → shrine bell in pack must open a living return path (Play + facts + reload)."""

from __future__ import annotations

from app.director.scene_package import build_scene_package
from app.engine.models import RollResult
from app.engine.service import GameEngine


def test_ask_nib_opens_labeled_return_travel_and_fact(monkeypatch):
    game = GameEngine()
    monkeypatch.setattr(
        game,
        "skill_check",
        lambda _hero, _skill, _dc: (RollResult("1d20", (20,), 0, 20), True, ""),
    )
    hero = game.create_character(1, "Bell", "human", "fighter")
    hero.location = "The Goblin Market"
    hero.quest_flags["bell_quest_accepted"] = True

    result, _ = game.resolve_action(hero, "ask Nib about the shrine bell", None)
    assert result.state_changed
    assert hero.quest_flags.get("bell_acquired") or hero.quest_flags.get("bell_found")
    assert any(item.casefold() == "shrine bell" for item in hero.inventory)

    pkg = build_scene_package(hero)
    assert pkg is not None
    ix = {row["interaction_id"]: row for row in pkg["interactions"]}
    assert "market.return_bell_to_caldus" in ix
    assert ix["market.return_bell_to_caldus"]["suggested_action_text"] == (
        "travel to The Shrine of the Forgotten"
    )
    assert any(
        "shrine bell" in fact.casefold() and "caldus" in fact.casefold()
        for fact in pkg["description_facts"]
    )
    # Soft "no longer his problem" alone is not enough — return obligation must be explicit.
    assert any("return" in fact.casefold() for fact in pkg["description_facts"])


def test_bell_return_chip_persists_across_reload_shape(monkeypatch):
    game = GameEngine()
    monkeypatch.setattr(
        game,
        "skill_check",
        lambda _hero, _skill, _dc: (RollResult("1d20", (20,), 0, 20), True, ""),
    )
    hero = game.create_character(1, "Bell", "human", "rogue")
    hero.location = "The Goblin Market"
    hero.quest_flags["bell_quest_accepted"] = True
    game.resolve_action(hero, "ask Nib about the shrine bell", None)

    reloaded = hero
    pkg = build_scene_package(reloaded)
    assert pkg is not None
    assert "market.return_bell_to_caldus" in {
        row["interaction_id"] for row in pkg["interactions"]
    }

    # After travel + return, chip clears.
    game.resolve_action(reloaded, "travel to The Shrine of the Forgotten", None)
    assert reloaded.location == "The Shrine of the Forgotten"
    returned, _ = game.resolve_action(reloaded, "return the shrine bell to Caldus", None)
    assert returned.state_changed
    assert reloaded.quest_flags.get("bell_quest_complete")

    reloaded.location = "The Goblin Market"
    pkg2 = build_scene_package(reloaded)
    assert pkg2 is not None
    assert "market.return_bell_to_caldus" not in {
        row["interaction_id"] for row in pkg2["interactions"]
    }
