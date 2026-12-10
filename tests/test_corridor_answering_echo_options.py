"""Abandoned vault chains in the corridor → Mara/Caldus/Nib living OPTIONS (inspect is not a dead end)."""

from __future__ import annotations

from app.campaign_facts import record_fact_for_quest_flag
from app.director.scene_package import build_scene_package
from app.engine.service import GameEngine


def _hero(location: str = "The Sunken Corridor", **flags: bool):
    game = GameEngine()
    hero = game.create_character(1, "Echo", "human", "fighter")
    hero.location = location
    hero.quest_flags.update(flags)
    return game, hero


def test_inspect_answering_echo_writes_fact_and_opens_mara_options():
    game, hero = _hero(mc_abandoned_prisoner=True, vault_unlocked=True)
    result, _ = game.resolve_action(hero, "inspect the answering chain scrapes", None)
    assert result.state_changed
    assert hero.quest_flags.get("corridor_answering_echo_studied")
    assert any(
        f.get("fact_id") == "clue:corridor:answering_chain_echo"
        for f in (hero.campaign_facts or [])
    )
    assert any(
        "Ask Mara" in line or "return" in line.casefold() or "Nib" in line
        for line in result.events
    )

    pkg = build_scene_package(hero)
    assert pkg is not None
    ix_ids = {row["interaction_id"] for row in pkg["interactions"]}
    assert "corridor.ask_mara_answering_chains" in ix_ids
    assert "corridor.return_answering_chains" in ix_ids
    assert "corridor.inspect_answering_echo" not in ix_ids
    echo = next(
        o for o in pkg["objects"] if o["object_id"] == "corridor_answering_chain_echo"
    )
    assert echo["state"] == "studied"
    assert echo["inspectable"] is False
    assert any("ask mara" in fact.casefold() for fact in pkg["description_facts"])


def test_ask_mara_about_answering_chains_and_caldus_notices_study():
    game, hero = _hero(
        mc_abandoned_prisoner=True,
        vault_unlocked=True,
        corridor_answering_echo_studied=True,
        mara_warned=True,
        heard_waterway_danger=True,
    )
    record_fact_for_quest_flag(hero, "corridor_answering_echo_studied")

    talk, _ = game.resolve_action(hero, "ask Mara about the answering chains", None)
    assert any(
        "scrape" in line.casefold() or "vault" in line.casefold() or "nib" in line.casefold()
        for line in talk.events
    )

    hero.location = "The Shrine of the Forgotten"
    shrine_pkg = build_scene_package(hero)
    assert shrine_pkg is not None
    assert any(
        "answering" in fact.casefold() or "scrap" in fact.casefold()
        for fact in shrine_pkg["description_facts"]
    )

    caldus, _ = game.resolve_action(hero, "talk to Caldus", None)
    assert any(
        "answering" in line.casefold() or "scrap" in line.casefold() or "guilt" in line.casefold()
        for line in caldus.events
    )


def test_answering_echo_study_persists_across_reload_shape():
    """Flag + campaign fact survive a round-trip through resolve → rebuild package."""
    game, hero = _hero(mc_abandoned_prisoner=True, vault_unlocked=True)
    game.resolve_action(hero, "study the answering chain scrapes", None)
    assert hero.quest_flags["corridor_answering_echo_studied"] is True

    # Simulate reload: rebuild from the same character state the API would rehydrate.
    reloaded = hero
    pkg = build_scene_package(reloaded)
    assert pkg is not None
    assert "corridor.ask_mara_answering_chains" in {
        row["interaction_id"] for row in pkg["interactions"]
    }
    assert any(
        f.get("fact_id") == "clue:corridor:answering_chain_echo"
        for f in (reloaded.campaign_facts or [])
    )
