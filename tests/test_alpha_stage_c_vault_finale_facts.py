"""Alpha Stage C — Vault ScenePackage fact when ready for Bell Warden."""

from __future__ import annotations

from app.director.chapter_one_scenes import VAULT
from app.director.scene_package import build_scene_package
from app.engine.service import GameEngine


def test_vault_fact_guides_pit_when_level_three_after_descent():
    game = GameEngine()
    hero = game.create_character(1, "Alpha Stage C", "human", "fighter")
    hero.location = VAULT
    hero.level = 3
    hero.quest_flags["vault_unlocked"] = True
    hero.quest_flags["vault_first_descent_story_awarded"] = True
    pkg = build_scene_package(hero)
    assert pkg is not None
    blob = " ".join(pkg["description_facts"]).casefold()
    assert "bell warden" in blob
    assert "pit" in blob or "descent" in blob


def test_vault_pit_ready_fact_absent_before_level_three():
    game = GameEngine()
    hero = game.create_character(1, "Alpha Stage C Low", "human", "fighter")
    hero.location = VAULT
    hero.level = 2
    hero.quest_flags["vault_unlocked"] = True
    hero.quest_flags["vault_first_descent_story_awarded"] = True
    pkg = build_scene_package(hero)
    assert pkg is not None
    facts = pkg["description_facts"]
    assert not any("you are strong enough" in f.casefold() for f in facts)
