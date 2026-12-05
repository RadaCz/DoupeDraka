"""State-aware Chapter One location atmosphere — travel + ScenePackage continuity."""

import random

from app.director.scene_package import build_scene_package
from app.engine.location_atmosphere import location_arrival_atmosphere
from app.engine.service import GameEngine


def _hero(location: str = "The Whispering Cellar", **flags):
    game = GameEngine(random.Random(7))
    hero = game.create_character(1, "Wanderer", "human", "fighter")
    hero.location = location
    hero.quest_flags.update(flags)
    return game, hero


def test_bandit_camp_atmosphere_changes_after_evidence():
    _, hero = _hero("The Bandit Camp")
    before = location_arrival_atmosphere(hero)
    assert "bandit captain drills" in before.casefold()

    hero.quest_flags["bandit_shrine_evidence"] = True
    after = location_arrival_atmosphere(hero)
    assert "drill-yard is empty" in after.casefold()
    assert "drills recruits" not in after.casefold()


def test_return_travel_narrates_post_evidence_camp():
    game, hero = _hero("The Goblin Market", bandit_shrine_evidence=True)
    hero.visited_locations = ["The Goblin Market", "The Bandit Camp"]
    result, _ = game._travel(hero, "travel to The Bandit Camp")
    assert result.state_changed
    assert hero.location == "The Bandit Camp"
    assert any("drill-yard is empty" in line.casefold() for line in result.events)
    assert not any("drills recruits" in line.casefold() for line in result.events)


def test_scene_package_bandit_camp_does_not_claim_living_captain_after_ledger():
    _, hero = _hero(
        "The Bandit Camp",
        bandit_shrine_evidence=True,
    )
    package = build_scene_package(hero)
    facts = " ".join(package.get("description_facts") or []).casefold()
    assert "drill-yard is empty" in facts
    assert "drills recruits" not in facts


def test_shrine_atmosphere_after_bell_return():
    _, hero = _hero("The Shrine of the Forgotten", bell_quest_complete=True)
    line = location_arrival_atmosphere(hero)
    assert "brass returned" in line.casefold()
    assert "asks you to return" not in line.casefold()


def test_pit_atmosphere_after_chapter_complete():
    _, hero = _hero(
        "The Bell Warden's Pit",
        vault_unlocked=True,
        chapter_one_complete=True,
    )
    line = location_arrival_atmosphere(hero)
    assert "quiet" in line.casefold()
    assert "stirs" not in line.casefold()
    package = build_scene_package(hero)
    facts = " ".join(package.get("description_facts") or []).casefold()
    assert "silence marks the end" in facts
    assert "bell warden stirs" not in facts


def test_fail_forward_ready_camp_points_to_steel():
    _, hero = _hero(
        "The Bandit Camp",
        bandit_stealth_challenge_done=True,
        bandit_social_challenge_done=True,
    )
    line = location_arrival_atmosphere(hero)
    assert "steel" in line.casefold()
    assert "drills recruits" not in line.casefold()
