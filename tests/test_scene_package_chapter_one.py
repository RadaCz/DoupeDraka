"""ScenePackage V1 vertical slice — Vault, Crypt, Shrine."""

import asyncio
import copy

import pytest
from fastapi.testclient import TestClient

from app.api import app, character_api_payload
from app.db import init_db
from app.director.chapter_one_scenes import CRYPT, SHRINE, VAULT
from app.director.scene_package import SCENE_PACKAGE_CONTENT_VERSION, build_scene_package
from app.engine.chapter_one_prep import FLAG_WARDEN_BELL_WEAKNESS
from app.engine.combat_effects import VAULT_HAZARD_FLAG
from app.engine.crypt_relic import FLAG_CLAIMED, FLAG_SARCOPHAGUS_INSPECTED
from app.engine.discoveries import clue_flag, location_slug
from app.engine.moral_choices import get_moral_choice_for_location, try_moral_choice
from app.engine.service import GameEngine

client = TestClient(app)


@pytest.fixture
def setup_db():
    asyncio.run(init_db())
    yield


@pytest.fixture
def auth(setup_db):
    client.post("/auth/register", json={"username": "scene_pkg", "password": "password123"})
    token = client.post(
        "/auth/login", json={"username": "scene_pkg", "password": "password123"}
    ).json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def _hero(game: GameEngine | None = None):
    game = game or GameEngine()
    hero = game.create_character(1, "Hero", "human", "fighter")
    return game, hero


def _ids(pkg: dict) -> set[str]:
    return {s["interaction_id"] for s in pkg["ui_suggestions"]}


def test_unsupported_location_returns_none():
    _, hero = _hero()
    hero.location = "Not A Real Place"
    assert build_scene_package(hero) is None


def test_all_nine_chapter_one_locations_have_scene_package():
    _, hero = _hero()
    expected = {
        "The Whispering Cellar",
        "The Sunken Corridor",
        "The Shrine of the Forgotten",
        "The Goblin Market",
        "The Vault of Echoes",
        "The Bell Warden's Pit",
        "The Forgotten Crypt",
        "The Bandit Camp",
        "The Underground River",
    }
    for loc in expected:
        hero.location = loc
        pkg = build_scene_package(hero)
        assert pkg is not None, loc
        assert pkg["content_version"] == SCENE_PACKAGE_CONTENT_VERSION
        assert pkg["location_id"] == loc
        assert isinstance(pkg.get("interactions"), list)


def test_vault_prisoner_hidden_before_first_vault_search():
    _, hero = _hero()
    hero.location = VAULT
    pkg = build_scene_package(hero)
    assert pkg is not None
    assert "vault.free_prisoner" not in _ids(pkg)
    assert "vault.abandon_prisoner" not in _ids(pkg)


def test_vault_prisoner_suggestions_after_hazard_flag():
    _, hero = _hero()
    hero.location = VAULT
    hero.quest_flags[VAULT_HAZARD_FLAG] = True
    pkg = build_scene_package(hero)
    assert "vault.free_prisoner" in _ids(pkg)
    assert "vault.abandon_prisoner" in _ids(pkg)


def test_vault_prisoner_hidden_after_choice():
    _, hero = _hero()
    hero.location = VAULT
    choice = get_moral_choice_for_location(VAULT)
    assert choice
    hero.quest_flags[choice.flag_key] = True
    hero.quest_flags["mc_freed_prisoner"] = True
    pkg = build_scene_package(hero)
    assert pkg
    assert "vault.free_prisoner" not in _ids(pkg)


def test_vault_echo_shard_only_when_held_and_unused():
    _, hero = _hero()
    hero.location = VAULT
    pkg = build_scene_package(hero)
    assert "vault.echo_shard_weakness" not in _ids(pkg)
    hero.inventory.append("Echo shard")
    pkg2 = build_scene_package(hero)
    assert "vault.echo_shard_weakness" in _ids(pkg2)
    hero.quest_flags[FLAG_WARDEN_BELL_WEAKNESS] = True
    pkg3 = build_scene_package(hero)
    assert "vault.echo_shard_weakness" not in _ids(pkg3)


def test_crypt_inspect_then_investigate_stages():
    _, hero = _hero()
    hero.location = CRYPT
    pkg = build_scene_package(hero)
    assert "crypt.inspect_sarcophagus" in _ids(pkg)
    assert "crypt.investigate_relic" not in _ids(pkg)
    hero.quest_flags[FLAG_SARCOPHAGUS_INSPECTED] = True
    pkg2 = build_scene_package(hero)
    assert "crypt.investigate_relic" in _ids(pkg2)
    assert "crypt.inspect_sarcophagus" not in _ids(pkg2)


def test_crypt_claimed_offers_survey_and_travel():
    """After the relic is claimed, local crypt chips are gone but travel exits remain (DM-4.3.1)."""
    _, hero = _hero()
    hero.location = CRYPT
    hero.quest_flags["crypt_relic_claimed"] = True
    pkg = build_scene_package(hero)
    ids = _ids(pkg)
    assert "explore.survey" in ids
    assert "travel.to_underground_river" in ids
    assert "crypt.inspect_sarcophagus" not in ids
    assert "crypt.investigate_relic" not in ids


def test_shrine_talk_before_bell_accepted():
    _, hero = _hero()
    hero.location = SHRINE
    pkg = build_scene_package(hero)
    assert "shrine.talk_caldus_bell" in _ids(pkg)


def test_shrine_return_bell_when_carrying():
    _, hero = _hero()
    hero.location = SHRINE
    hero.quest_flags["bell_quest_accepted"] = True
    hero.quest_flags["bell_acquired"] = True
    hero.inventory.append("Shrine bell")
    pkg = build_scene_package(hero)
    assert "shrine.return_bell" in _ids(pkg)
    assert "shrine.talk_caldus_bell" not in _ids(pkg)


def test_shrine_altar_hidden_before_shrine_engagement():
    _, hero = _hero()
    hero.location = SHRINE
    pkg = build_scene_package(hero)
    assert "shrine.altar_take" not in _ids(pkg)
    assert "shrine.altar_respect" not in _ids(pkg)


def test_shrine_altar_moral_after_quest_accepted():
    _, hero = _hero()
    hero.location = SHRINE
    hero.quest_flags["bell_quest_accepted"] = True
    pkg = build_scene_package(hero)
    assert "shrine.altar_take" in _ids(pkg)
    assert "shrine.altar_respect" in _ids(pkg)
    hero.quest_flags["mc_altar_seen"] = True
    pkg2 = build_scene_package(hero)
    assert "shrine.altar_take" not in _ids(pkg2)


def test_shrine_bowl_inspect_until_clue():
    _, hero = _hero()
    hero.location = SHRINE
    pkg = build_scene_package(hero)
    assert "shrine.inspect_bowl" in _ids(pkg)
    hero.quest_flags[clue_flag(location_slug(SHRINE))] = True
    pkg2 = build_scene_package(hero)
    assert "shrine.inspect_bowl" not in _ids(pkg2)


def test_build_is_deterministic():
    _, hero = _hero()
    hero.location = VAULT
    hero.inventory.append("Echo shard")
    a = build_scene_package(hero)
    b = build_scene_package(hero)
    assert a == b
    assert a["content_version"] == SCENE_PACKAGE_CONTENT_VERSION


def test_build_does_not_mutate_character():
    _, hero = _hero()
    hero.location = CRYPT
    before_flags = copy.deepcopy(hero.quest_flags)
    before_inventory = list(hero.inventory)
    build_scene_package(hero)
    assert hero.quest_flags == before_flags
    assert hero.inventory == before_inventory


def test_character_api_payload_includes_scene_package():
    _, hero = _hero()
    hero.location = CRYPT
    payload = character_api_payload(hero)
    assert "scene_package" in payload
    assert payload["scene_package"]["schema_version"] == 1
    assert payload["scene_package"]["location_id"] == CRYPT


def test_crypt_suggestion_actions_resolve_via_engine():
    game, hero = _hero()
    hero.location = CRYPT
    pkg = build_scene_package(hero)
    inspect = next(s for s in pkg["ui_suggestions"] if s["interaction_id"] == "crypt.inspect_sarcophagus")
    result, monster = game.resolve_action(hero, inspect["action"], None)
    assert monster is None
    assert result.state_changed
    assert hero.quest_flags.get(FLAG_SARCOPHAGUS_INSPECTED)
    pkg2 = build_scene_package(hero)
    assert "crypt.investigate_relic" in _ids(pkg2)


def test_vault_prisoner_chip_action_matches_moral_handler():
    _, hero = _hero()
    hero.location = VAULT
    hero.quest_flags[VAULT_HAZARD_FLAG] = True
    pkg = build_scene_package(hero)
    action = next(s for s in pkg["ui_suggestions"] if s["interaction_id"] == "vault.free_prisoner")["action"]
    outcome = try_moral_choice(hero, action)
    assert outcome is not None
    assert outcome[2] is True
    assert hero.quest_flags.get("mc_freed_prisoner")


def test_crypt_claim_travel_still_allowed_after_relic():
    game = GameEngine()
    hero = game.create_character(1, "Hero", "human", "fighter")
    hero.location = CRYPT
    hero.quest_flags[FLAG_SARCOPHAGUS_INSPECTED] = True
    hero.quest_flags[FLAG_CLAIMED] = True
    hero.quest_flags["crypt_relic_claimed"] = True
    travel, monster = game.resolve_action(hero, "travel to The Underground River", None)
    assert monster is None
    assert travel.state_changed
    assert hero.location == "The Underground River"


def test_get_character_includes_scene_package_after_travel(auth):
    created = client.post("/characters/presets/tank", headers=auth).json()
    cid = created["id"]
    for action in (
        "travel to The Sunken Corridor",
        "travel to The Underground River",
        "travel to The Forgotten Crypt",
    ):
        resp = client.post(
            f"/characters/{cid}/actions",
            headers=auth,
            json={"action": action},
        )
        assert resp.status_code == 200, action
    state = client.get(f"/characters/{cid}", headers=auth).json()
    assert "scene_package" in state
    assert state["scene_package"]["location_id"] == CRYPT
    assert any(
        s["interaction_id"] == "crypt.inspect_sarcophagus"
        for s in state["scene_package"]["ui_suggestions"]
    )