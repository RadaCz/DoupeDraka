"""Shared short-rest feature resource restore — Cleric/Fighter contract."""

from app.engine.feature_resources import (
    feature_resource_catalog,
    restore_short_rest_exhaustible_features,
)
from app.engine.models import CharacterState


def _hero(klass: str, *, level: int = 1) -> CharacterState:
    return CharacterState(
        id="feat-res-test",
        owner_id=1,
        name="Tester",
        race="human",
        character_class=klass,
        level=level,
        hp=10,
        max_hp=10,
        abilities={
            "strength": 10,
            "dexterity": 10,
            "constitution": 10,
            "intelligence": 10,
            "wisdom": 14,
            "charisma": 10,
        },
    )


def test_restore_refills_spent_channel_divinity_at_level_2():
    cleric = _hero("cleric", level=2)
    cleric.channel_divinity_available = False
    notes = restore_short_rest_exhaustible_features(cleric)
    assert cleric.channel_divinity_available is True
    assert notes == ["Channel Divinity is available again."]


def test_restore_skips_channel_before_level_2():
    cleric = _hero("cleric", level=1)
    cleric.channel_divinity_available = False
    notes = restore_short_rest_exhaustible_features(cleric)
    assert cleric.channel_divinity_available is False
    assert notes == []


def test_restore_is_noop_when_channel_already_ready():
    cleric = _hero("cleric", level=2)
    cleric.channel_divinity_available = True
    notes = restore_short_rest_exhaustible_features(cleric)
    assert notes == []


def test_restore_still_refills_fighter_short_rest_features():
    fighter = _hero("fighter", level=2)
    fighter.second_wind_available = False
    fighter.action_surge_available = False
    notes = restore_short_rest_exhaustible_features(fighter)
    assert fighter.second_wind_available is True
    assert fighter.action_surge_available is True
    assert "Second Wind is available again." in notes
    assert "Action Surge is available again." in notes


def test_feature_resource_catalog_lists_channel_divinity():
    ids = {row["feature_id"] for row in feature_resource_catalog()}
    assert "channel_divinity" in ids
    assert "second_wind" in ids
