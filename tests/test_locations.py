import random

import pytest

from app.engine.locations import (
    LOCATIONS,
    is_travel_action,
    travel_allowed,
    travel_destination,
    travel_destination_or_first_hop,
    travel_lock_reason,
    travel_targets_current_location,
)
from app.engine.models import CharacterState, RollResult
from app.engine.service import GameEngine


def test_location_graph_is_connected():
    assert set(LOCATIONS) == {
        "The Whispering Cellar",
        "The Sunken Corridor",
        "The Shrine of the Forgotten",
        "The Goblin Market",
        "The Moonbroken Landing",
        "The Soft Ledger Cut",
        "The North Brass Yard",
        "The Broken Moon Wharf",
        "The Vault of Echoes",
        "The Bell Warden's Pit",
        "The Forgotten Crypt",
        "The Bandit Camp",
        "The Underground River",
    }
    for name, location in LOCATIONS.items():
        for destination in location.connections:
            assert destination in LOCATIONS
            assert name in LOCATIONS[destination].connections


@pytest.mark.parametrize(
    ("action", "expected"),
    [
        ("travel to The Sunken Corridor", "The Sunken Corridor"),
        ("leave for The Sunken Corridor", "The Sunken Corridor"),
        ("go to the shrine of the forgotten", None),
        ("cestuj do The Sunken Corridor", "The Sunken Corridor"),
        ("attack the goblin", None),
        ("leave him", None),
    ],
)
def test_travel_destination_parsing(action, expected):
    assert travel_destination("The Whispering Cellar", action) == expected
    if expected:
        assert is_travel_action(action)
    elif action.startswith("leave him"):
        assert not is_travel_action(action)


def test_travel_targets_current_location_article_insensitive():
    assert travel_targets_current_location(
        "The Forgotten Crypt",
        "travel to forgotten crypt",
    )
    assert not travel_targets_current_location(
        "The Underground River",
        "travel to The Forgotten Crypt",
    )


def test_travel_already_here_from_engine(monkeypatch):
    game = GameEngine(random.Random(7))
    hero = game.create_character(1, "Vela", "human", "rogue", abilities={
        "strength": 10, "dexterity": 14, "constitution": 12,
        "intelligence": 10, "wisdom": 10, "charisma": 10,
    })
    hero.location = "The Forgotten Crypt"
    result, monster = game.resolve_action(hero, "travel to The Forgotten Crypt", None)
    assert monster is None
    assert result.events == ["You are already here."]
    assert not result.state_changed
    assert hero.location == "The Forgotten Crypt"


def test_travel_destination_ignores_missing_the_article():
    assert travel_destination(
        "The Shrine of the Forgotten",
        "travel to Vault of Echoes",
    ) == "The Vault of Echoes"
    assert travel_destination(
        "The Forgotten Crypt",
        "travel to underground river",
    ) == "The Underground River"


def test_travel_first_hop_when_goal_not_adjacent():
    flags = {"vault_unlocked": True}
    hop = travel_destination_or_first_hop(
        "The Bell Warden's Pit",
        "travel to Shrine of the Forgotten",
        flags,
    )
    assert hop == "The Vault of Echoes"


def test_vault_route_requires_story_unlock():
    assert not travel_allowed("The Vault of Echoes", {})
    assert not travel_allowed("The Vault of Echoes", {"vault_hint_given": True})
    assert not travel_allowed("The Vault of Echoes", {"bell_quest_complete": True})
    assert travel_allowed("The Vault of Echoes", {"vault_unlocked": True})
    assert travel_lock_reason("The Vault of Echoes", {}) == "Locked — complete the shrine bell quest first."
    assert travel_lock_reason("The Vault of Echoes", {"bell_quest_complete": True}) is not None
    assert travel_lock_reason("The Vault of Echoes", {"vault_unlocked": True}) is None


def test_bell_quest_branch_resolves_in_order(monkeypatch):
    game = GameEngine(random.Random(3))
    monkeypatch.setattr(
        game,
        "skill_check",
        lambda _hero, _skill, _dc: (RollResult("1d20", (20,), 0, 20), True, ""),
    )
    hero = game.create_character(1, "Arin", "human", "fighter", abilities={
        "strength": 14, "dexterity": 12, "constitution": 12,
        "intelligence": 10, "wisdom": 10, "charisma": 10,
    })
    hero.location = "The Shrine of the Forgotten"
    hero.quest_flags = {}

    accept, _ = game.resolve_action(hero, "talk to Caldus about the shrine bell", None)
    assert hero.quest_flags.get("bell_quest_accepted")
    assert accept.state_changed

    hero.location = "The Goblin Market"
    find, _ = game.resolve_action(hero, "ask Nib about the shrine bell", None)
    assert hero.quest_flags.get("bell_found")
    assert hero.quest_flags.get("bell_acquired")
    assert "Shrine bell" in hero.inventory

    hero.location = "The Shrine of the Forgotten"
    complete, _ = game.resolve_action(hero, "return the shrine bell to Caldus", None)
    assert hero.quest_flags.get("bell_quest_complete")
    assert hero.xp >= 30
    assert complete.state_changed
    assert not travel_allowed("The Vault of Echoes", hero.quest_flags)

    reveal, _ = game.resolve_action(hero, "talk to Caldus about the vault", None)
    assert reveal.state_changed
    assert hero.quest_flags.get("vault_unlocked")
    assert travel_allowed("The Vault of Echoes", hero.quest_flags)
