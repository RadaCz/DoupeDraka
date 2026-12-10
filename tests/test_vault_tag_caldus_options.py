"""Vault shrine tag → Caldus accept + Market follow OPTIONS (living NPC, not flavor-only)."""

from __future__ import annotations

from dataclasses import asdict

from app.db import decode_character_state, encode_character_state
from app.director.scene_package import build_scene_package
from app.engine.discoveries import FLAG_VAULT_SHRINE_TAG_STUDIED
from app.engine.equipment import load_character_state
from app.engine.service import GameEngine


def test_vault_tag_opens_caldus_accept_chip_then_market_follow_and_reload():
    game = GameEngine()
    hero = game.create_character(1, "Tag", "human", "fighter")
    hero.location = "The Vault of Echoes"
    hero.quest_flags["vault_unlocked"] = True
    hero.quest_flags["vault_falling_stones_triggered"] = True

    inspected, _ = game.resolve_action(hero, "inspect the rusted key ring", None)
    assert inspected.state_changed
    assert hero.quest_flags.get(FLAG_VAULT_SHRINE_TAG_STUDIED)

    vault_pkg = build_scene_package(hero)
    assert vault_pkg is not None
    assert "vault.take_tag_to_caldus" in {
        row["interaction_id"] for row in vault_pkg["interactions"]
    }

    hero.location = "The Shrine of the Forgotten"
    shrine = build_scene_package(hero)
    assert shrine is not None
    bell_chip = next(
        row for row in shrine["interactions"] if row["interaction_id"] == "shrine.talk_caldus_bell"
    )
    assert "vault" in bell_chip["label"].casefold() or "tag" in bell_chip["label"].casefold()
    assert "tag" in bell_chip["suggested_action_text"].casefold()
    assert any("ask him" in fact.casefold() or "vault" in fact.casefold() for fact in shrine["description_facts"])

    accept, _ = game.resolve_action(hero, "ask Caldus about the vault tag", None)
    assert accept.state_changed
    assert hero.quest_flags.get("bell_quest_accepted")
    assert any("nib" in line.casefold() or "market" in line.casefold() for line in accept.events)

    after = build_scene_package(hero)
    assert after is not None
    ix_ids = {row["interaction_id"] for row in after["interactions"]}
    assert "shrine.talk_caldus_bell" not in ix_ids
    assert "shrine.follow_vault_tag_to_market" in ix_ids

    payload = encode_character_state(asdict(hero))
    restored = load_character_state(decode_character_state(payload))
    assert restored.quest_flags.get(FLAG_VAULT_SHRINE_TAG_STUDIED)
    assert restored.quest_flags.get("bell_quest_accepted")
