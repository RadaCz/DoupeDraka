"""Under level 3 with vault open: Play must not sell the Pit as a ready climax."""

from dataclasses import asdict

from app.db import decode_character_state, encode_character_state
from app.director.scene_package import build_scene_package
from app.engine.service import GameEngine
from app.engine.models import CharacterState


def _vault_open_underleveled(*, level: int = 1):
    game = GameEngine()
    hero = game.create_character(1, "Under", "human", "fighter")
    hero.level = level
    hero.quest_flags.update(
        {
            "bell_quest_accepted": True,
            "bell_acquired": True,
            "bell_quest_complete": True,
            "vault_hint_given": True,
            "vault_unlocked": True,
            "vault_first_descent_story_awarded": True,
        }
    )
    return game, hero


def test_vault_underlevel_scouts_pit_instead_of_ready_travel():
    _game, hero = _vault_open_underleveled(level=2)
    hero.location = "The Vault of Echoes"
    pkg = build_scene_package(hero)
    ids = {ix["interaction_id"] for ix in pkg["interactions"]}
    assert "prep.scout_pit_rim_underleveled" in ids
    assert "travel.to_bell_warden_s_pit" not in ids
    assert "prep.seek_crypt_relic_power" in ids
    blob = " ".join(pkg["description_facts"]).casefold()
    assert "level 3" in blob
    assert "crypt" in blob or "bandit" in blob


def test_vault_level_3_offers_ready_pit_travel():
    _game, hero = _vault_open_underleveled(level=3)
    hero.location = "The Vault of Echoes"
    pkg = build_scene_package(hero)
    ids = {ix["interaction_id"] for ix in pkg["interactions"]}
    assert "travel.to_bell_warden_s_pit" in ids
    assert "prep.scout_pit_rim_underleveled" not in ids
    assert "prep.seek_crypt_relic_power" not in ids


def test_pit_underlevel_fact_and_no_face_chip_survives_reload():
    game, hero = _vault_open_underleveled(level=1)
    hero.location = "The Vault of Echoes"
    result, _ = game.resolve_action(hero, "travel to The Bell Warden's Pit", None)
    assert result.state_changed
    assert hero.location == "The Bell Warden's Pit"
    pkg = build_scene_package(hero)
    ids = {ix["interaction_id"] for ix in pkg["interactions"]}
    assert "pit.attack_warden" not in ids
    blob = " ".join(pkg["description_facts"]).casefold()
    assert "level 3" in blob
    assert "prep.seek_crypt_relic_via_route" in ids or "prep.seek_crypt_relic_power" in ids

    restored = CharacterState(**decode_character_state(encode_character_state(asdict(hero))))
    restored.location = "The Bell Warden's Pit"
    again = build_scene_package(restored)
    again_ids = {ix["interaction_id"] for ix in again["interactions"]}
    assert "pit.attack_warden" not in again_ids
    assert "level 3" in " ".join(again["description_facts"]).casefold()
