"""Vault shrine-tag key ring → Caldus / return-bell living OPTIONS (inspect is not a dead end)."""

from __future__ import annotations

from app.campaign_facts import record_fact_for_quest_flag
from app.db import decode_character_state, encode_character_state
from app.director.scene_package import build_scene_package
from app.engine.service import GameEngine
from dataclasses import asdict


def _hero(location: str = "The Vault of Echoes", **flags: bool):
    game = GameEngine()
    hero = game.create_character(1, "Tagger", "human", "fighter")
    hero.location = location
    hero.quest_flags.update(flags)
    return game, hero


def test_inspect_vault_shrine_tag_writes_fact_and_opens_caldus_options():
    game, hero = _hero(vault_unlocked=True)
    result, _ = game.resolve_action(hero, "inspect the rusted key ring", None)
    assert result.state_changed
    assert hero.quest_flags.get("disc_clue_vault_of_echoes")
    assert any(
        f.get("fact_id") == "clue:vault:shrine_tag_keyring"
        for f in (hero.campaign_facts or [])
    )
    assert any("return what was stolen" in line.casefold() or "Caldus" in line for line in result.events)

    pkg = build_scene_package(hero)
    assert pkg is not None
    ix_ids = {row["interaction_id"] for row in pkg["interactions"]}
    assert "vault.take_tag_to_caldus" in ix_ids
    assert "vault.inspect_shrine_tag" not in ix_ids
    keyring = next(o for o in pkg["objects"] if o["object_id"] == "vault_shrine_tag_keyring")
    assert keyring["state"] == "studied"
    assert keyring["inspectable"] is False
    assert any("caldus" in fact.casefold() or "stolen" in fact.casefold() for fact in pkg["description_facts"])


def test_vault_tag_with_bell_opens_return_chip_and_caldus_notices():
    game, hero = _hero(
        vault_unlocked=True,
        disc_clue_vault_of_echoes=True,
        bell_acquired=True,
        bell_quest_accepted=True,
    )
    record_fact_for_quest_flag(hero, "disc_clue_vault_of_echoes")

    pkg = build_scene_package(hero)
    assert pkg is not None
    assert "vault.return_tag_bell" in {row["interaction_id"] for row in pkg["interactions"]}

    hero.location = "The Shrine of the Forgotten"
    shrine_pkg = build_scene_package(hero)
    assert shrine_pkg is not None
    assert any(
        "tag" in fact.casefold() or "stolen" in fact.casefold() or "brass" in fact.casefold()
        for fact in shrine_pkg["description_facts"]
    )

    caldus, _ = game.resolve_action(hero, "talk to Caldus", None)
    assert any(
        "tag" in line.casefold() or "stolen" in line.casefold() or "return" in line.casefold()
        for line in caldus.events
    )


def test_vault_shrine_tag_persists_across_reload():
    game, hero = _hero(vault_unlocked=True)
    game.resolve_action(hero, "inspect the rusted key ring", None)
    blob = encode_character_state(asdict(hero))
    restored = decode_character_state(blob)
    again = game.create_character(2, "Reload", "human", "fighter")
    again.location = restored["location"]
    again.quest_flags.update(restored["quest_flags"])
    again.campaign_facts = list(restored.get("campaign_facts") or [])
    pkg = build_scene_package(again)
    assert pkg is not None
    assert "vault.take_tag_to_caldus" in {row["interaction_id"] for row in pkg["interactions"]}
    assert any(
        f.get("fact_id") == "clue:vault:shrine_tag_keyring"
        for f in (again.campaign_facts or [])
    )
