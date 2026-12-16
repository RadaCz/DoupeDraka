"""Bandit Camp survey bounty → Market confront OPTIONS (survey is not a flavor dead end)."""

from __future__ import annotations

import random
from dataclasses import asdict

import pytest

from app.db import decode_character_state, encode_character_state
from app.director.scene_package import build_scene_package
from app.engine.discoveries import clue_flag, location_slug, track_flag
from app.engine.equipment import load_character_state
from app.engine.models import SAFE_RESPAWN_LOCATION
from app.engine.service import GameEngine
from tests.combat_turn_helpers import finish_survey_encounter


@pytest.mark.parametrize(("seed", "outcome"), [(0, "quiet"), (2, "victory"), (405, "defeat")])
def test_bandit_survey_bounty_opens_follow_market_chip_and_reload(seed, outcome):
    game = GameEngine(random.Random(seed))
    hero = game.create_character(1, "Bounty", "human", "fighter")
    hero.location = "The Bandit Camp"
    hero.quest_flags["vault_unlocked"] = True
    slug = location_slug(hero.location)
    hero.quest_flags[track_flag(slug)] = True

    result, monster = game.resolve_action(hero, "search The Bandit Camp", None)
    assert result.state_changed
    assert hero.in_combat == (outcome != "quiet")
    assert (monster is not None) == hero.in_combat
    if monster is not None:
        finish_survey_encounter(game, hero, monster)
    assert not hero.in_combat

    assert hero.quest_flags.get(clue_flag(slug))
    assert hero.quest_flags.get("bandit_bounty_read")
    if outcome == "defeat":
        assert (hero.location, hero.hp) == (SAFE_RESPAWN_LOCATION, 1)
        hub = build_scene_package(hero)
        assert "bandit.follow_bounty_to_market" not in {row["interaction_id"] for row in hub["interactions"]}
        for stop in ("The Sunken Corridor", "The Shrine of the Forgotten", "The Goblin Market", "The Bandit Camp"):
            _, foe = game.resolve_action(hero, f"travel to {stop}", None)
            assert hero.location == stop and foe is None
    assert hero.location == "The Bandit Camp"

    pkg = build_scene_package(hero)
    assert pkg is not None
    ix_ids = {row["interaction_id"] for row in pkg["interactions"]}
    assert "bandit.follow_bounty_to_market" in ix_ids
    assert "bandit.read_bounty" not in ix_ids

    follow = next(
        row for row in pkg["interactions"] if row["interaction_id"] == "bandit.follow_bounty_to_market"
    )
    travel_text = follow.get("suggested_action_text") or "travel to The Goblin Market"
    travel, travel_monster = game.resolve_action(hero, travel_text, None)
    if travel_monster is not None:
        finish_survey_encounter(game, hero, travel_monster)
    assert not hero.in_combat
    assert hero.location == "The Goblin Market", (
        f"expected Market after labeled follow travel; at {hero.location}; events={travel.events}"
    )

    market = build_scene_package(hero)
    assert market is not None
    assert "market.press_camp_bounty" in {row["interaction_id"] for row in market["interactions"]}

    payload = encode_character_state(asdict(hero))
    restored = load_character_state(decode_character_state(payload))
    assert restored.quest_flags.get("bandit_bounty_read")
    assert restored.quest_flags.get(clue_flag(slug))
    assert restored.location == "The Goblin Market"
