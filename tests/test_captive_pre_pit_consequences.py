"""Vault captive fate must be felt before the Bell Warden fight — not only at chapter end."""

from __future__ import annotations

from app.director.scene_package import build_scene_package
from app.engine.combat_effects import VAULT_GUILT_HAZARD_FLAG, VAULT_HAZARD_FLAG
from app.engine.location_atmosphere import location_arrival_atmosphere
from app.engine.service import GameEngine

VAULT = "The Vault of Echoes"
PIT = "The Bell Warden's Pit"


def _vault_ready(**flags):
    game = GameEngine()
    hero = game.create_character(910_001, "CaptivePath", "human", "fighter")
    hero.level = 3
    hero.location = VAULT
    hero.quest_flags["vault_unlocked"] = True
    hero.quest_flags["vault_first_descent_story_awarded"] = True
    hero.quest_flags.update(flags)
    return game, hero


def test_freed_captive_shapes_pit_arrival_and_scene():
    game, hero = _vault_ready(mc_freed_prisoner=True)
    result, _ = game.resolve_action(hero, f"travel to {PIT}", None)
    assert result.state_changed
    assert hero.location == PIT
    joined = " ".join(result.events).casefold()
    assert "scribe" in joined or "chalk" in joined
    assert "warden" in joined

    atmosphere = location_arrival_atmosphere(hero).casefold()
    assert "scribe" in atmosphere or "chalk" in atmosphere
    assert "abandoned" not in atmosphere

    pkg = build_scene_package(hero)
    assert pkg is not None
    facts = " ".join(pkg.get("description_facts") or []).casefold()
    assert "chalk" in facts or "scribe" in facts or "manacle" in facts
    object_ids = {obj["object_id"] for obj in pkg.get("objects") or []}
    assert "pit_scribe_chalk_rim" in object_ids
    assert "pit_answering_chains" not in object_ids


def test_abandoned_captive_shapes_different_pit_arrival_and_scene():
    game, hero = _vault_ready(mc_abandoned_prisoner=True)
    result, _ = game.resolve_action(hero, f"travel to {PIT}", None)
    assert result.state_changed
    assert hero.location == PIT
    joined = " ".join(result.events).casefold()
    assert "prisoner" in joined or "chain" in joined
    assert "chalk" not in joined
    assert "left behind" in joined or "you left" in joined or "abandoned" in joined

    atmosphere = location_arrival_atmosphere(hero).casefold()
    assert "prisoner" in atmosphere or "chain" in atmosphere
    assert "chalk" not in atmosphere
    assert "left behind" in atmosphere or "you left" in atmosphere

    pkg = build_scene_package(hero)
    assert pkg is not None
    facts = " ".join(pkg.get("description_facts") or []).casefold()
    assert "prisoner" in facts or "chain" in facts or "toll" in facts
    object_ids = {obj["object_id"] for obj in pkg.get("objects") or []}
    assert "pit_answering_chains" in object_ids
    assert "pit_scribe_chalk_rim" not in object_ids


def test_no_captive_choice_keeps_baseline_pit_arrival():
    _, hero = _vault_ready()
    hero.location = PIT
    atmosphere = location_arrival_atmosphere(hero).casefold()
    assert "scribe" not in atmosphere
    assert "prisoner you left" not in atmosphere
    assert "bell warden" in atmosphere


def test_vault_still_shows_trail_or_prisoner_before_travel():
    _, freed = _vault_ready(mc_freed_prisoner=True)
    freed_pkg = build_scene_package(freed)
    freed_facts = " ".join(freed_pkg.get("description_facts") or []).casefold()
    assert "chalk" in freed_facts or "pit" in freed_facts
    freed_objects = {obj["object_id"] for obj in freed_pkg.get("objects") or []}
    assert "vault_scribe_chalk_trail" in freed_objects

    _, abandoned = _vault_ready(mc_abandoned_prisoner=True)
    abandoned_pkg = build_scene_package(abandoned)
    abandoned_facts = " ".join(abandoned_pkg.get("description_facts") or []).casefold()
    assert "prisoner" in abandoned_facts or "warden" in abandoned_facts
    abandoned_objects = {obj["object_id"] for obj in abandoned_pkg.get("objects") or []}
    assert "vault_captive" in abandoned_objects


def test_captive_flags_survive_reload_projection():
    """ScenePackage rebuild after flag persistence still differs by path."""
    _, freed = _vault_ready(mc_freed_prisoner=True)
    freed.location = PIT
    freed_pkg = build_scene_package(freed)
    _, abandoned = _vault_ready(mc_abandoned_prisoner=True)
    abandoned.location = PIT
    abandoned_pkg = build_scene_package(abandoned)
    freed_blob = " ".join(freed_pkg.get("description_facts") or []).casefold()
    abandoned_blob = " ".join(abandoned_pkg.get("description_facts") or []).casefold()
    assert freed_blob != abandoned_blob
    assert ("chalk" in freed_blob) != ("chalk" in abandoned_blob) or (
        "scribe" in freed_blob and "prisoner you left" not in freed_blob
    )


def test_abandon_guilt_tremor_applies_dc_bonus_after_first_stones():
    """First stones surface the captive; abandon's DC+2 must land on a later explore."""
    game, hero = _vault_ready(**{VAULT_HAZARD_FLAG: True, "mc_abandoned_prisoner": True})
    result, _ = game.resolve_action(hero, "search the vault", None)
    assert result.state_changed
    assert hero.quest_flags.get(VAULT_GUILT_HAZARD_FLAG)
    joined = " ".join(result.events)
    assert "Guilt for the chained prisoner" in joined
    assert "save DC increased" in joined
    save = (result.save_facts or {}).get("save") or {}
    assert int(save.get("dc") or 0) == 15  # base 13 + abandon bonus 2
    assert (result.save_facts or {}).get("hazard_id") == "vault_guilt_stones"
    assert (result.save_facts or {}).get("dc_bonus") == 2
    # One-shot: a second search must not re-fire the guilt tremor.
    again, _ = game.resolve_action(hero, "search the vault", None)
    assert "Guilt for the chained prisoner" not in " ".join(again.events)
