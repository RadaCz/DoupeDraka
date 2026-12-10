"""Bandit Camp survey bounty → Market confront OPTIONS (survey is not a flavor dead end)."""

from __future__ import annotations

from dataclasses import asdict

from app.db import decode_character_state, encode_character_state
from app.director.scene_package import build_scene_package
from app.engine.discoveries import clue_flag, location_slug, track_flag
from app.engine.equipment import load_character_state
from app.engine.service import GameEngine


def test_bandit_survey_bounty_opens_follow_market_chip_and_reload():
    game = GameEngine()
    hero = game.create_character(1, "Bounty", "human", "fighter")
    hero.location = "The Bandit Camp"
    hero.quest_flags["vault_unlocked"] = True
    slug = location_slug(hero.location)
    hero.quest_flags[track_flag(slug)] = True

    result, _ = game.resolve_action(hero, "search The Bandit Camp", None)
    assert result.state_changed
    assert hero.quest_flags.get(clue_flag(slug))
    assert hero.quest_flags.get("bandit_bounty_read")
    assert any("market" in line.casefold() or "nib" in line.casefold() for line in result.events)

    pkg = build_scene_package(hero)
    assert pkg is not None
    ix_ids = {row["interaction_id"] for row in pkg["interactions"]}
    assert "bandit.follow_bounty_to_market" in ix_ids
    assert "bandit.read_bounty" not in ix_ids

    hero.location = "The Goblin Market"
    market = build_scene_package(hero)
    assert market is not None
    assert "market.press_camp_bounty" in {row["interaction_id"] for row in market["interactions"]}

    payload = encode_character_state(asdict(hero))
    restored = load_character_state(decode_character_state(payload))
    assert restored.quest_flags.get("bandit_bounty_read")
    assert restored.quest_flags.get(clue_flag(slug))
