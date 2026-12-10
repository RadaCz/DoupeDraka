"""Pit rim chalk/chains → last prep OPTIONS before the Warden (inspect is not a dead end)."""

from __future__ import annotations

from app.director.scene_package import build_scene_package
from app.engine.service import GameEngine


def _pit_hero(**flags: bool):
    game = GameEngine()
    hero = game.create_character(1, "Rim", "human", "fighter")
    hero.level = 3
    hero.location = "The Bell Warden's Pit"
    hero.quest_flags["vault_unlocked"] = True
    hero.quest_flags["vault_first_descent_story_awarded"] = True
    hero.quest_flags.update(flags)
    return game, hero


def test_freed_rim_chalk_inspect_opens_prep_and_face_warden():
    game, hero = _pit_hero(mc_freed_prisoner=True)
    result, _ = game.resolve_action(hero, "inspect the chalk scrapes on the pit rim", None)
    assert result.state_changed
    assert hero.quest_flags.get("pit_rim_captive_echo_studied")
    assert any(
        f.get("fact_id") == "clue:pit:captive_rim_echo" for f in (hero.campaign_facts or [])
    )
    assert any("Face the Bell Warden" in line or "warden" in line.casefold() for line in result.events)

    pkg = build_scene_package(hero)
    assert pkg is not None
    ix_ids = {row["interaction_id"] for row in pkg["interactions"]}
    assert "pit.attack_warden" in ix_ids
    assert "pit.inspect_scribe_chalk_rim" not in ix_ids
    assert "pit.return_vault_chalk_prep" in ix_ids
    chalk = next(o for o in pkg["objects"] if o["object_id"] == "pit_scribe_chalk_rim")
    assert chalk["state"] == "studied"
    assert chalk["inspectable"] is False


def test_abandoned_rim_chains_inspect_logs_guilt_cost():
    game, hero = _pit_hero(mc_abandoned_prisoner=True)
    result, _ = game.resolve_action(hero, "inspect the answering chains from the vault", None)
    assert result.state_changed
    assert hero.quest_flags.get("pit_rim_captive_echo_studied")
    assert any("prisoner" in line.casefold() or "guilt" in line.casefold() for line in result.events)

    pkg = build_scene_package(hero)
    assert pkg is not None
    ix_ids = {row["interaction_id"] for row in pkg["interactions"]}
    assert "pit.attack_warden" in ix_ids
    assert "pit.inspect_answering_chains" not in ix_ids
    chains = next(o for o in pkg["objects"] if o["object_id"] == "pit_answering_chains")
    assert chains["state"] == "studied"
