"""Bandit Camp bounty notice → Market OPTIONS + Nib admission (environment depth)."""

from __future__ import annotations

from app.director.scene_package import build_scene_package
from app.engine.service import GameEngine


def _hero(location: str = "The Bandit Camp", **flags: bool):
    game = GameEngine()
    hero = game.create_character(1, "Bounty", "human", "fighter")
    hero.location = location
    hero.quest_flags.update(flags)
    return game, hero


def test_bounty_notice_writes_fact_and_market_travel_option():
    game, hero = _hero()
    result, _ = game.resolve_action(hero, "inspect the bounty notice", None)
    assert result.state_changed
    assert hero.quest_flags.get("bandit_bounty_read")
    assert any(
        f.get("fact_id") == "clue:bandit:bounty_market_fence" for f in (hero.campaign_facts or [])
    )
    assert any("Goblin Market" in line for line in result.events)

    pkg = build_scene_package(hero)
    assert pkg is not None
    ix_ids = {row["interaction_id"] for row in pkg["interactions"]}
    assert "bandit.follow_bounty_to_market" in ix_ids


def test_confront_nib_with_bounty_persists_and_opens_market_options():
    game, hero = _hero(
        "The Goblin Market",
        bandit_bounty_read=True,
        bell_quest_accepted=True,
    )
    from app.campaign_facts import record_fact_for_quest_flag

    record_fact_for_quest_flag(hero, "bandit_bounty_read")

    pkg = build_scene_package(hero)
    assert pkg is not None
    assert any(ix["interaction_id"] == "market.press_camp_bounty" for ix in pkg["interactions"])
    assert any(
        "bounty" in fact.casefold() and "nib" in fact.casefold()
        for fact in pkg["description_facts"]
    )

    result, _ = game.resolve_action(hero, "confront Nib with the camp bounty", None)
    assert result.state_changed
    assert hero.quest_flags.get("bandit_bounty_pressed_on_nib")
    assert hero.quest_flags.get("bell_market_rumor")
    assert any(
        f.get("fact_id") == "bargain:nib:camp_bounty_confronted"
        for f in (hero.campaign_facts or [])
    )

    pkg2 = build_scene_package(hero)
    assert pkg2 is not None
    assert all(ix["interaction_id"] != "market.press_camp_bounty" for ix in pkg2["interactions"])
    assert any("already admitted" in fact.casefold() for fact in pkg2["description_facts"])

    talk, _ = game.resolve_action(hero, "talk to Nib", None)
    assert any("bounty" in line.casefold() for line in talk.events)
