"""Wet corridor footprints → Mara/Caldus living OPTIONS (inspect is not a dead end)."""

from __future__ import annotations

from app.director.scene_package import build_scene_package
from app.engine.service import GameEngine


def _hero(location: str = "The Sunken Corridor", **flags: bool):
    game = GameEngine()
    hero = game.create_character(1, "Tracker", "human", "fighter")
    hero.location = location
    hero.quest_flags.update(flags)
    return game, hero


def test_inspect_wet_tracks_writes_fact_and_opens_mara_options():
    game, hero = _hero()
    result, _ = game.resolve_action(hero, "inspect the wet footprints", None)
    assert result.state_changed
    assert hero.quest_flags.get("disc_track_sunken_corridor")
    assert hero.quest_flags.get("shrine_trail_noted")
    assert any(
        f.get("fact_id") == "clue:corridor:wet_tracks_to_shrine"
        for f in (hero.campaign_facts or [])
    )
    assert any("Ask Mara" in line or "follow them" in line.casefold() for line in result.events)

    pkg = build_scene_package(hero)
    assert pkg is not None
    ix_ids = {row["interaction_id"] for row in pkg["interactions"]}
    assert "corridor.ask_mara_tracks" in ix_ids
    assert "corridor.follow_tracks_to_shrine" in ix_ids
    assert any("ask mara" in fact.casefold() for fact in pkg["description_facts"])


def test_ask_mara_about_tracks_warns_and_caldus_notices_trail():
    game, hero = _hero(
        disc_track_sunken_corridor=True,
        shrine_trail_noted=True,
    )
    from app.campaign_facts import record_fact_for_quest_flag

    record_fact_for_quest_flag(hero, "disc_track_sunken_corridor")

    talk, _ = game.resolve_action(hero, "ask Mara about the wet footprints", None)
    assert talk.state_changed
    assert hero.quest_flags.get("mara_warned")
    assert any("footprint" in line.casefold() or "trail" in line.casefold() for line in talk.events)

    hero.location = "The Shrine of the Forgotten"
    shrine_pkg = build_scene_package(hero)
    assert shrine_pkg is not None
    assert any("damp footprint" in fact.casefold() or "corridor" in fact.casefold() for fact in shrine_pkg["description_facts"])

    caldus, _ = game.resolve_action(hero, "talk to Caldus", None)
    assert any("damp" in line.casefold() or "corridor" in line.casefold() for line in caldus.events)
