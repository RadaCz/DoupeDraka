"""Pit wall toll carving → Bell Chorus lore + Vault prep OPTIONS (inspect is not a dead end)."""

from __future__ import annotations

from app.campaign_facts import record_fact_for_quest_flag
from app.director.scene_package import build_scene_package
from app.engine.bell_warden_boss import FLAG_SAGE_LORE, maybe_bell_warden_phase_transition
from app.engine.encounters import build_monster
from app.engine.service import GameEngine


def _pit_hero(**flags: bool):
    game = GameEngine()
    hero = game.create_character(1, "Toll", "human", "fighter")
    hero.level = 3
    hero.location = "The Bell Warden's Pit"
    hero.quest_flags["vault_unlocked"] = True
    hero.quest_flags["vault_first_descent_story_awarded"] = True
    hero.quest_flags.update(flags)
    return game, hero


def test_inspect_toll_carving_writes_lore_and_opens_face_or_prep():
    game, hero = _pit_hero()
    # Zero-prep first-timer: toll lore must still open Caldus + Vault OPTIONS (not Attack alone).
    result, _ = game.resolve_action(hero, "inspect the toll carving on the wall", None)
    assert result.state_changed
    assert hero.quest_flags.get("pit_toll_carving_studied")
    assert hero.quest_flags.get(FLAG_SAGE_LORE)
    assert any(
        f.get("fact_id") == "clue:pit:warden_toll_carving" for f in (hero.campaign_facts or [])
    )
    assert any("Wisdom" in line or "Chorus" in line for line in result.events)

    pkg = build_scene_package(hero)
    assert pkg is not None
    ix_ids = {row["interaction_id"] for row in pkg["interactions"]}
    assert "pit.attack_warden" in ix_ids
    assert "pit.inspect_toll_carving" not in ix_ids
    assert "pit.ask_caldus_after_toll" in ix_ids
    assert "pit.return_vault_after_toll_lore" in ix_ids
    carving = next(o for o in pkg["objects"] if o["object_id"] == "pit_warden_toll_carving")
    assert carving["state"] == "studied"
    assert carving["inspectable"] is False
    assert any("toll" in fact.casefold() or "chorus" in fact.casefold() for fact in pkg["description_facts"])


def test_caldus_teaches_chorus_from_toll_lore_and_reload():
    from dataclasses import asdict

    from app.db import decode_character_state, encode_character_state
    from app.engine.chapter_one_prep import FLAG_VAULT_BRIEFED_BANDITS, chorus_prep_active
    from app.engine.equipment import load_character_state

    game, hero = _pit_hero(pit_toll_carving_studied=True, sage_vault_toll_lore=True)
    record_fact_for_quest_flag(hero, "pit_toll_carving_studied")
    record_fact_for_quest_flag(hero, "sage_vault_toll_lore")
    hero.location = "The Shrine of the Forgotten"

    pkg = build_scene_package(hero)
    assert pkg is not None
    assert "shrine.ask_caldus_warden_tolls" in {row["interaction_id"] for row in pkg["interactions"]}
    assert any("ask him" in fact.casefold() or "toll" in fact.casefold() for fact in pkg["description_facts"])

    brief, _ = game.resolve_action(hero, "ask Caldus about the Warden's tolls", None)
    assert brief.state_changed
    assert hero.quest_flags.get(FLAG_VAULT_BRIEFED_BANDITS)
    assert chorus_prep_active(hero.quest_flags)
    assert any("Wisdom" in line or "DC 11" in line or "rhythm" in line.casefold() for line in brief.events)

    pkg2 = build_scene_package(hero)
    assert "shrine.ask_caldus_warden_tolls" not in {
        row["interaction_id"] for row in pkg2["interactions"]
    }

    payload = encode_character_state(asdict(hero))
    restored = load_character_state(decode_character_state(payload))
    assert restored.quest_flags.get(FLAG_VAULT_BRIEFED_BANDITS)
    assert restored.quest_flags.get("pit_toll_carving_studied")


def test_toll_lore_feeds_bell_chorus_warning_and_caldus_notices(monkeypatch):
    game, hero = _pit_hero(pit_toll_carving_studied=True, sage_vault_toll_lore=True)
    record_fact_for_quest_flag(hero, "pit_toll_carving_studied")
    record_fact_for_quest_flag(hero, "sage_vault_toll_lore")

    hero.in_combat = True
    monster = build_monster("normal", "bell_warden")
    monster.hp = max(1, monster.max_hp // 2)
    events, _facts = maybe_bell_warden_phase_transition(game, hero, monster)
    joined = " ".join(events)
    assert "Vault lore" in joined or "Wisdom save" in joined or "chorus" in joined.casefold()

    hero.in_combat = False
    hero.location = "The Shrine of the Forgotten"
    shrine_pkg = build_scene_package(hero)
    assert shrine_pkg is not None
    assert any("toll" in fact.casefold() or "chorus" in fact.casefold() for fact in shrine_pkg["description_facts"])
    assert "shrine.ask_caldus_warden_tolls" in {
        row["interaction_id"] for row in shrine_pkg["interactions"]
    }

    caldus, _ = game.resolve_action(hero, "talk to Caldus", None)
    assert any("toll" in line.casefold() or "chorus" in line.casefold() or "wisdom" in line.casefold() for line in caldus.events)


def test_toll_carving_persists_across_reload_shape():
    game, hero = _pit_hero()
    game.resolve_action(hero, "study the toll carving on the wall", None)
    assert hero.quest_flags["pit_toll_carving_studied"] is True
    assert hero.quest_flags[FLAG_SAGE_LORE] is True

    pkg = build_scene_package(hero)
    assert pkg is not None
    assert "pit.inspect_toll_carving" not in {row["interaction_id"] for row in pkg["interactions"]}
    assert any(
        f.get("fact_id") == "clue:pit:warden_toll_carving" for f in (hero.campaign_facts or [])
    )
