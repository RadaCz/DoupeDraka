"""E2E-only API hooks — configuration gate and HTTP contract."""

from __future__ import annotations

import asyncio
import uuid

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import update

from app.api import E2E_TEST_BOT_TOKEN, app, e2e_hooks_enabled
from app.db import CharacterRecord, Session, decode_character_state, encode_character_state, init_db
from app.settings import get_settings

pytestmark = pytest.mark.integration


@pytest.fixture
def setup_db():
    asyncio.run(init_db())
    yield


def _clear_settings_cache() -> None:
    get_settings.cache_clear()


@pytest.fixture
def client(setup_db):
    return TestClient(app)


def test_e2e_hooks_disabled_by_default(monkeypatch):
    monkeypatch.delenv("E2E_HOOKS_ENABLED", raising=False)
    monkeypatch.setenv("BOT_TOKEN", E2E_TEST_BOT_TOKEN)
    monkeypatch.setenv("APP_ENVIRONMENT", "test")
    _clear_settings_cache()
    assert not e2e_hooks_enabled()
    _clear_settings_cache()


def test_e2e_hooks_require_explicit_opt_in(monkeypatch):
    monkeypatch.setenv("E2E_HOOKS_ENABLED", "false")
    monkeypatch.setenv("BOT_TOKEN", E2E_TEST_BOT_TOKEN)
    monkeypatch.setenv("APP_ENVIRONMENT", "test")
    _clear_settings_cache()
    assert not e2e_hooks_enabled()
    _clear_settings_cache()


def test_e2e_hooks_enabled_in_test_harness(monkeypatch):
    monkeypatch.setenv("E2E_HOOKS_ENABLED", "true")
    monkeypatch.setenv("BOT_TOKEN", E2E_TEST_BOT_TOKEN)
    monkeypatch.setenv("APP_ENVIRONMENT", "test")
    _clear_settings_cache()
    assert e2e_hooks_enabled()
    _clear_settings_cache()


def test_e2e_hooks_blocked_in_production_even_with_opt_in(monkeypatch):
    monkeypatch.setenv("E2E_HOOKS_ENABLED", "true")
    monkeypatch.setenv("BOT_TOKEN", E2E_TEST_BOT_TOKEN)
    monkeypatch.setenv("APP_ENVIRONMENT", "production")
    _clear_settings_cache()
    assert not e2e_hooks_enabled()
    _clear_settings_cache()


def test_e2e_hooks_wrong_token(monkeypatch):
    monkeypatch.setenv("E2E_HOOKS_ENABLED", "true")
    monkeypatch.setenv("BOT_TOKEN", "wrong-token")
    monkeypatch.setenv("APP_ENVIRONMENT", "test")
    _clear_settings_cache()
    assert not e2e_hooks_enabled()
    _clear_settings_cache()


def _register_headers(client: TestClient) -> tuple[dict, str]:
    user = f"e2e-{uuid.uuid4().hex[:8]}"
    client.post("/auth/register", json={"username": user, "password": "password123"})
    token = client.post("/auth/login", json={"username": user, "password": "password123"}).json()[
        "access_token"
    ]
    headers = {"Authorization": f"Bearer {token}"}
    char_id = client.post(
        "/characters",
        json={"name": "Hook Hero", "race": "human", "character_class": "fighter"},
        headers=headers,
    ).json()["id"]
    return headers, char_id


def test_all_e2e_endpoints_hidden_without_opt_in(client, monkeypatch):
    monkeypatch.delenv("E2E_HOOKS_ENABLED", raising=False)
    monkeypatch.setenv("BOT_TOKEN", E2E_TEST_BOT_TOKEN)
    monkeypatch.setenv("APP_ENVIRONMENT", "test")
    _clear_settings_cache()
    headers, char_id = _register_headers(client)
    before = client.get(f"/characters/{char_id}", headers=headers).json()
    before_gold = before.get("gold", before.get("character", {}).get("gold"))
    before_flags = dict(before.get("quest_flags") or before.get("character", {}).get("quest_flags") or {})
    before_inventory = list(before.get("inventory") or before.get("character", {}).get("inventory") or [])
    for path in (
        f"/characters/{char_id}/__e2e/fallen",
        f"/characters/{char_id}/__e2e/bandit-ledger-evidence",
        f"/characters/{char_id}/__e2e/cellar-goblin-combat",
        f"/characters/{char_id}/__e2e/white-shards",
        f"/characters/{char_id}/__e2e/green-crafted",
    ):
        assert client.post(path, headers=headers).status_code == 404
    after = client.get(f"/characters/{char_id}", headers=headers).json()
    after_gold = after.get("gold", after.get("character", {}).get("gold"))
    after_flags = dict(after.get("quest_flags") or after.get("character", {}).get("quest_flags") or {})
    after_inventory = list(after.get("inventory") or after.get("character", {}).get("inventory") or [])
    assert after_gold == before_gold
    assert after_flags == before_flags
    assert after_inventory == before_inventory
    _clear_settings_cache()


def test_e2e_endpoints_hidden_in_production_with_test_token(client, monkeypatch):
    monkeypatch.setenv("E2E_HOOKS_ENABLED", "true")
    monkeypatch.setenv("BOT_TOKEN", E2E_TEST_BOT_TOKEN)
    monkeypatch.setenv("APP_ENVIRONMENT", "production")
    _clear_settings_cache()
    headers, char_id = _register_headers(client)
    assert (
        client.post(f"/characters/{char_id}/__e2e/bandit-ledger-evidence", headers=headers).status_code == 404
    )
    _clear_settings_cache()


def test_e2e_hooks_owner_and_endpoints(client, monkeypatch):
    monkeypatch.setenv("E2E_HOOKS_ENABLED", "true")
    monkeypatch.setenv("BOT_TOKEN", E2E_TEST_BOT_TOKEN)
    monkeypatch.setenv("APP_ENVIRONMENT", "test")
    _clear_settings_cache()

    headers, char_id = _register_headers(client)
    # foreign owner
    other = f"e2e-other-{uuid.uuid4().hex[:8]}"
    client.post("/auth/register", json={"username": other, "password": "password123"})
    other_token = client.post("/auth/login", json={"username": other, "password": "password123"}).json()[
        "access_token"
    ]
    foreign = {"Authorization": f"Bearer {other_token}"}
    assert client.post(f"/characters/{char_id}/__e2e/fallen", headers=foreign).status_code == 404

    fallen = client.post(f"/characters/{char_id}/__e2e/fallen", headers=headers)
    assert fallen.status_code == 200
    assert fallen.json()["character"]["hp"] == 0

    evidence = client.post(f"/characters/{char_id}/__e2e/bandit-ledger-evidence", headers=headers)
    assert evidence.status_code == 200
    evidence_body = evidence.json()
    evidence_flags = evidence_body.get("quest_flags") or evidence_body["character"]["quest_flags"]
    assert evidence_flags.get("bandit_shrine_evidence")

    combat = client.post(f"/characters/{char_id}/__e2e/cellar-goblin-combat", headers=headers)
    assert combat.status_code == 200
    combat_body = combat.json()
    hero = combat_body if combat_body.get("in_combat") is not None else combat_body["character"]
    assert hero["in_combat"] is True
    assert hero["combat_turn"] == "player"
    _clear_settings_cache()


def test_e2e_white_shard_pack_stops_at_five_and_spares_echo(client, monkeypatch):
    monkeypatch.setenv("E2E_HOOKS_ENABLED", "true")
    monkeypatch.setenv("BOT_TOKEN", E2E_TEST_BOT_TOKEN)
    monkeypatch.setenv("APP_ENVIRONMENT", "test")
    _clear_settings_cache()
    headers, char_id = _register_headers(client)
    path = f"/characters/{char_id}/__e2e/white-shards"
    first = client.post(path, headers=headers)
    assert first.status_code == 200
    inventory = first.json()["inventory"]
    assert inventory.count("White shard") == 5
    assert "Green shard" not in inventory
    assert "Echo shard" not in inventory
    again = client.post(path, headers=headers)
    assert again.status_code == 200
    assert again.json()["inventory"].count("White shard") == 5
    assert "Echo shard" not in again.json()["inventory"]
    _clear_settings_cache()


def test_e2e_pin_next_skill_success_flag(client, monkeypatch):
    monkeypatch.setenv("E2E_HOOKS_ENABLED", "true")
    monkeypatch.setenv("BOT_TOKEN", E2E_TEST_BOT_TOKEN)
    monkeypatch.setenv("APP_ENVIRONMENT", "test")
    monkeypatch.setenv("E2E_RNG_SEED", "27")
    _clear_settings_cache()
    headers, char_id = _register_headers(client)
    pin = client.post(f"/characters/{char_id}/__e2e/pin-next-skill-success", headers=headers)
    assert pin.status_code == 200
    flags = pin.json().get("quest_flags") or pin.json().get("character", {}).get("quest_flags") or {}
    assert flags.get("e2e_pin_next_skill_success") is True
    _clear_settings_cache()


def test_e2e_echo_spell_prep_refreshes_cleric_rite_spells(client, monkeypatch):
    monkeypatch.setenv("E2E_HOOKS_ENABLED", "true")
    monkeypatch.setenv("BOT_TOKEN", E2E_TEST_BOT_TOKEN)
    monkeypatch.setenv("APP_ENVIRONMENT", "test")
    _clear_settings_cache()
    user = f"e2e-{uuid.uuid4().hex[:8]}"
    client.post("/auth/register", json={"username": user, "password": "password123"})
    token = client.post("/auth/login", json={"username": user, "password": "password123"}).json()[
        "access_token"
    ]
    headers = {"Authorization": f"Bearer {token}"}
    char_id = client.post(
        "/characters",
        json={"name": "Cleric Prep", "race": "human", "character_class": "cleric"},
        headers=headers,
    ).json()["id"]
    prep = client.post(f"/characters/{char_id}/__e2e/wizard-echo-spell-prep", headers=headers)
    assert prep.status_code == 200
    body = prep.json()
    char = body.get("character") or body
    prepared = char.get("prepared_spells") or []
    assert "Detect Magic" in prepared
    assert "Guidance" in prepared
    _clear_settings_cache()


def test_e2e_wizard_echo_spell_prep_refreshes_detect_magic(client, monkeypatch):
    monkeypatch.setenv("E2E_HOOKS_ENABLED", "true")
    monkeypatch.setenv("BOT_TOKEN", E2E_TEST_BOT_TOKEN)
    monkeypatch.setenv("APP_ENVIRONMENT", "test")
    _clear_settings_cache()
    user = f"e2e-{uuid.uuid4().hex[:8]}"
    client.post("/auth/register", json={"username": user, "password": "password123"})
    token = client.post("/auth/login", json={"username": user, "password": "password123"}).json()[
        "access_token"
    ]
    headers = {"Authorization": f"Bearer {token}"}
    char_id = client.post(
        "/characters",
        json={"name": "Wizard Prep", "race": "elf", "character_class": "wizard"},
        headers=headers,
    ).json()["id"]
    prep = client.post(f"/characters/{char_id}/__e2e/wizard-echo-spell-prep", headers=headers)
    assert prep.status_code == 200
    body = prep.json()
    char = body.get("character") or body
    prepared = char.get("prepared_spells") or []
    known = char.get("known_spells") or []
    assert "Detect Magic" in known
    assert "Detect Magic" in prepared
    slots = char.get("spell_slots") or {}
    assert int(slots.get(1, slots.get("1", 0)) or 0) >= 2
    _clear_settings_cache()


def test_e2e_echo_charm_payoff_seeds_bind_charm(client, monkeypatch):
    monkeypatch.setenv("E2E_HOOKS_ENABLED", "true")
    monkeypatch.setenv("BOT_TOKEN", E2E_TEST_BOT_TOKEN)
    monkeypatch.setenv("APP_ENVIRONMENT", "test")
    _clear_settings_cache()
    headers, char_id = _register_headers(client)
    path = f"/characters/{char_id}/__e2e/echo-charm-payoff"
    first = client.post(path, headers=headers)
    assert first.status_code == 200
    body = first.json()
    flags = body.get("quest_flags") or body["character"]["quest_flags"]
    inventory = body.get("inventory") or body["character"]["inventory"]
    assert flags.get("echo_ward_bound")
    assert flags.get("green_hand_campaign_complete")
    assert flags.get("green_hand_courier_met")
    assert "Echo warning charm" in inventory
    assert not flags.get("echo_charm_shrine_blessing")
    again = client.post(path, headers=headers)
    assert again.status_code == 409
    _clear_settings_cache()


def test_e2e_echo_fight_payoff_seeds_steel_dust(client, monkeypatch):
    monkeypatch.setenv("E2E_HOOKS_ENABLED", "true")
    monkeypatch.setenv("BOT_TOKEN", E2E_TEST_BOT_TOKEN)
    monkeypatch.setenv("APP_ENVIRONMENT", "test")
    _clear_settings_cache()
    headers, char_id = _register_headers(client)
    path = f"/characters/{char_id}/__e2e/echo-fight-payoff"
    first = client.post(path, headers=headers)
    assert first.status_code == 200
    body = first.json()
    flags = body.get("quest_flags") or body["character"]["quest_flags"]
    inventory = body.get("inventory") or body["character"]["inventory"]
    assert flags.get("echo_ward_fought")
    assert flags.get("echo_ward_complete")
    assert not flags.get("echo_ward_bound")
    assert flags.get("green_hand_courier_met")
    assert "Muted brass dust" in inventory
    again = client.post(path, headers=headers)
    assert again.status_code == 409
    _clear_settings_cache()


def test_e2e_echo_silence_payoff_seeds_mute_dust(client, monkeypatch):
    monkeypatch.setenv("E2E_HOOKS_ENABLED", "true")
    monkeypatch.setenv("BOT_TOKEN", E2E_TEST_BOT_TOKEN)
    monkeypatch.setenv("APP_ENVIRONMENT", "test")
    _clear_settings_cache()
    headers, char_id = _register_headers(client)
    path = f"/characters/{char_id}/__e2e/echo-silence-payoff"
    first = client.post(path, headers=headers)
    assert first.status_code == 200
    body = first.json()
    flags = body.get("quest_flags") or body["character"]["quest_flags"]
    inventory = body.get("inventory") or body["character"]["inventory"]
    assert flags.get("echo_ward_silenced")
    assert flags.get("echo_ward_complete")
    assert not flags.get("echo_ward_bound")
    assert "Muted brass dust" in inventory
    again = client.post(path, headers=headers)
    assert again.status_code == 409
    _clear_settings_cache()


def test_e2e_chapter_one_natural_closure_seeds_shrine_campaign_bridge(client, monkeypatch):
    monkeypatch.setenv("E2E_HOOKS_ENABLED", "true")
    monkeypatch.setenv("BOT_TOKEN", E2E_TEST_BOT_TOKEN)
    monkeypatch.setenv("APP_ENVIRONMENT", "test")
    _clear_settings_cache()
    headers, char_id = _register_headers(client)
    path = f"/characters/{char_id}/__e2e/chapter-one-natural-closure?character_class=rogue&seed=2"
    first = client.post(path, headers=headers)
    assert first.status_code == 200
    body = first.json()
    flags = body.get("quest_flags") or body["character"]["quest_flags"]
    assert flags.get("chapter_one_complete")
    assert flags.get("caldus_warden_victory_reported")
    assert flags.get("e2e_natural_chapter_closure")
    assert not flags.get("green_hand_quest_accepted")
    location = body.get("location") or body["character"]["location"]
    assert location == "The Shrine of the Forgotten"
    again = client.post(path, headers=headers)
    assert again.status_code == 409
    _clear_settings_cache()


def test_e2e_green_hand_post_coda_seeds_shrine_ready(client, monkeypatch):
    monkeypatch.setenv("E2E_HOOKS_ENABLED", "true")
    monkeypatch.setenv("BOT_TOKEN", E2E_TEST_BOT_TOKEN)
    monkeypatch.setenv("APP_ENVIRONMENT", "test")
    _clear_settings_cache()
    headers, char_id = _register_headers(client)
    path = f"/characters/{char_id}/__e2e/green-hand-post-coda"
    first = client.post(path, headers=headers)
    assert first.status_code == 200
    body = first.json()
    flags = body.get("quest_flags") or body["character"]["quest_flags"]
    assert flags.get("chapter_one_complete")
    assert flags.get("caldus_warden_victory_reported")
    assert flags.get("mc_helped_bandit")
    location = body.get("location") or body["character"]["location"]
    assert location == "The Shrine of the Forgotten"
    again = client.post(path, headers=headers)
    assert again.status_code == 409
    _clear_settings_cache()


def test_e2e_green_crafted_longsword_is_one_row_and_one_green(client, monkeypatch):
    monkeypatch.setenv("E2E_HOOKS_ENABLED", "true")
    monkeypatch.setenv("BOT_TOKEN", E2E_TEST_BOT_TOKEN)
    monkeypatch.setenv("APP_ENVIRONMENT", "test")
    _clear_settings_cache()
    headers, char_id = _register_headers(client)
    path = f"/characters/{char_id}/__e2e/green-crafted"
    first = client.post(path, headers=headers)
    assert first.status_code == 200
    body = first.json()
    inventory = body["inventory"]
    assert inventory.count("longsword") == 1
    assert inventory.count("Green shard") == 1
    assert "spark residue" not in inventory
    assert "Echo shard" not in inventory
    crafted = [
        entry for entry in body["item_instances"]
        if str(entry.get("name", "")).casefold() == "longsword" and entry.get("crafted_from_green")
    ]
    assert len(crafted) == 1
    assert not crafted[0].get("enchantment")
    again = client.post(path, headers=headers)
    assert again.status_code == 200
    second = again.json()
    assert second["inventory"].count("longsword") == 1
    assert second["inventory"].count("Green shard") == 1
    assert "Echo shard" not in second["inventory"]
    assert "spark residue" not in second["inventory"]
    _clear_settings_cache()


def test_e2e_hook_version_conflict_returns_409(client, monkeypatch):
    from concurrent.futures import ThreadPoolExecutor

    monkeypatch.setenv("E2E_HOOKS_ENABLED", "true")
    monkeypatch.setenv("BOT_TOKEN", E2E_TEST_BOT_TOKEN)
    monkeypatch.setenv("APP_ENVIRONMENT", "test")
    _clear_settings_cache()
    headers, char_id = _register_headers(client)
    path = f"/characters/{char_id}/__e2e/bandit-ledger-evidence"

    def _seed():
        return client.post(path, headers=headers)

    with ThreadPoolExecutor(max_workers=2) as pool:
        first, second = pool.map(lambda _: _seed(), range(2))
    statuses = sorted([first.status_code, second.status_code])
    assert statuses == [200, 409]
    _clear_settings_cache()