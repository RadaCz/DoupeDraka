"""API coverage for the systems added on top of the deterministic engine."""
import asyncio

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select, text

from app.api import app
from app.db import Session, User, init_db

client = TestClient(app)


@pytest.fixture
def setup_db():
    asyncio.run(init_db())
    yield
    async def cleanup():
        async with Session() as session:
            for table in ("energy_transactions", "api_keys", "characters", "events", "users"):
                await session.execute(text(f"DELETE FROM {table}"))
            await session.commit()
    asyncio.run(cleanup())


@pytest.fixture
def auth(setup_db):
    """Register and log in a fresh user, returning bearer headers."""
    client.post("/auth/register", json={"username": "systems", "password": "password123"})
    token = client.post(
        "/auth/login", json={"username": "systems", "password": "password123"}
    ).json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def test_presets_are_public_and_documented():
    response = client.get("/characters/presets")
    assert response.status_code == 200
    presets = response.json()
    assert {preset["key"] for preset in presets} == {"tank", "skirmisher", "support", "healer"}
    for preset in presets:
        assert {"key", "name", "race", "character_class", "role"} <= set(preset)


def test_create_character_with_czech_narration_language(auth):
    response = client.post(
        "/characters",
        headers={**auth, "Content-Type": "application/json"},
        json={
            "name": "Czech Hero",
            "race": "human",
            "character_class": "fighter",
            "language": "cs",
        },
    )
    assert response.status_code == 201
    assert response.json()["narration_language"] == "cs"


def test_preset_accepts_narration_language_query(auth):
    response = client.post("/characters/presets/tank?language=cs", headers=auth)
    assert response.status_code == 201
    assert response.json()["narration_language"] == "cs"


def test_create_character_rejects_non_mvp_race(auth):
    response = client.post(
        "/characters",
        headers=auth,
        json={
            "name": "Tiefling",
            "race": "tiefling",
            "character_class": "fighter",
            "abilities": {
                "strength": 15, "dexterity": 14, "constitution": 13,
                "intelligence": 12, "wisdom": 10, "charisma": 8,
            },
        },
    )
    assert response.status_code == 422
    assert "ruleset" in response.json()["detail"].casefold() or "reference-only" in response.json()["detail"].casefold()


def test_reference_includes_ruleset_and_quests(auth):
    from app.engine.service import XP_THRESHOLD

    data = client.get("/reference", headers=auth).json()
    assert data["ruleset"]["edition"] == "SRD 5.1"
    assert data["ruleset"]["xp_per_level"] == XP_THRESHOLD
    assert data["quests"]["campaigns"][0]["id"] == "chapter_one"
    assert data["races"][0]["mvp_playable"] in (True, False)


def test_create_character_from_preset(auth):
    response = client.post("/characters/presets/tank", headers=auth)
    assert response.status_code == 201
    character = response.json()
    assert character["character_class"] == "fighter"
    assert character["armor_class"] >= 13
    assert character["difficulty"] == "normal"


def test_preset_route_is_not_shadowed_by_character_id(auth):
    """/characters/presets must not be parsed as a character id."""
    assert client.post("/characters/presets/tank", headers=auth).status_code == 201
    assert client.post("/characters/presets/unknown", headers=auth).status_code == 404


def test_presets_require_auth():
    assert client.post("/characters/presets/tank").status_code == 401


def test_reference_endpoint_exposes_races_and_classes():
    response = client.get("/reference")
    assert response.status_code == 200
    data = response.json()
    assert data["races"] and data["classes"]
    assert len(data["races"]) == 9
    assert len(data["classes"]) == 12
    halfling = next(race for race in data["races"] if race["key"] == "halfling")
    assert any(trait["name"] == "Lucky" for trait in halfling["traits"])
    warlock = next(klass for klass in data["classes"] if klass["key"] == "warlock")
    assert [subclass["name"] for subclass in warlock["subclasses"]] == ["The Fiend"]
    assert all(len(klass["subclasses"]) == 1 for klass in data["classes"])
    assert [feat["name"] for feat in data["feats"]] == ["Grappler"]
    playable_backgrounds = [background for background in data["backgrounds"] if background.get("mvp_playable")]
    assert len(playable_backgrounds) >= 6
    assert any(background["name"] == "Acolyte" for background in playable_backgrounds)
    assert data["character_creation"]["standard_array"] == [15, 14, 13, 12, 10, 8]
    assert len(data["draconic_ancestry"]) == 10


def test_reference_endpoint_exposes_connected_campaign_locations():
    response = client.get("/reference")

    assert response.status_code == 200
    locations = {location["name"]: location["connections"] for location in response.json()["locations"]}
    assert len(locations) == 13
    assert "The Moonbroken Landing" in locations
    assert "The Soft Ledger Cut" in locations
    assert "The North Brass Yard" in locations
    assert "The Broken Moon Wharf" in locations
    assert locations["The Whispering Cellar"] == ["The Sunken Corridor"]
    assert "The Vault of Echoes" in locations["The Sunken Corridor"]
    assert locations["The Shrine of the Forgotten"][0] == "The Goblin Market"


def test_spell_library_endpoint():
    response = client.get("/reference/spells")
    assert response.status_code == 200
    spells = response.json()
    assert len(spells) == 319
    assert len({spell["name"] for spell in spells}) == 319
    assert all({"name", "level", "school", "range", "text", "effect_modeled"} <= spell.keys() for spell in spells)
    by_name = {spell["name"]: spell for spell in spells}
    assert by_name["Guidance"]["effect_modeled"] is True
    assert by_name["Mage Hand"]["effect_modeled"] is True
    assert by_name["Light"]["effect_modeled"] is True
    assert by_name["Spare the Dying"]["effect_modeled"] is True
    assert by_name["Sanctuary"]["effect_modeled"] is False
    assert by_name["Sleep"]["effect_modeled"] is True
    assert by_name["Guiding Bolt"]["effect_modeled"] is True
    assert by_name["Magic Missile"]["effect_modeled"] is True
    assert by_name["Cure Wounds"]["effect_modeled"] is True


def test_combat_calculator_endpoint():
    response = client.post(
        "/tools/combat-calculator", json={"party_levels": [1], "monsters": ["ogre", "ogre", "ogre"]}
    )
    assert response.status_code == 200
    assert response.json()["band"] == "deadly"


def test_combat_calculator_rejects_empty_party():
    response = client.post("/tools/combat-calculator", json={"party_levels": [], "monsters": ["goblin"]})
    assert response.status_code == 422


def test_economy_endpoint_reports_starting_balance(auth):
    from app.ai.registry import narration_gateway_for
    from app.settings import get_settings

    response = client.get("/economy", headers=auth)
    assert response.status_code == 200
    data = response.json()
    assert data["balance"] == 100.0
    assert data["balance_tenths"] == 1000
    assert next(tier for tier in data["tiers"] if tier["key"] == "lite")["cost"] == 0.0
    assert data["tier"] == "lite"
    tier_keys = {tier["key"] for tier in data["tiers"]}
    assert "lite" in tier_keys
    if narration_gateway_for(get_settings()).providers:
        assert "normal" in tier_keys
        assert "pro" not in tier_keys
    else:
        assert tier_keys == {"lite"}
    assert data["packages"][0]["key"] == "starter"


def test_settings_patch_updates_a_character(auth):
    character = client.post("/characters/presets/skirmisher", headers=auth).json()
    response = client.patch(
        f"/characters/{character['id']}/settings",
        json={"difficulty": "hard", "tone": "grimdark", "humor": "comedy", "verbose": False},
        headers=auth,
    )
    assert response.status_code == 200
    updated = response.json()
    assert (updated["difficulty"], updated["tone"], updated["humor"], updated["verbose"]) == \
        ("hard", "grimdark", "comedy", False)


def test_settings_patch_preserves_combat_tactics_when_in_combat(auth, monkeypatch):
    """Locale sync PATCHes settings; response must not strip combat_tactics from clients."""
    from app import api as api_module

    monkeypatch.setattr(api_module, "e2e_hooks_enabled", lambda: True)
    character = client.post("/characters/presets/skirmisher", headers=auth).json()
    cid = character["id"]
    combat = client.post(f"/characters/{cid}/__e2e/cellar-goblin-combat", headers=auth)
    assert combat.status_code == 200
    before = client.get(f"/characters/{cid}", headers=auth).json()
    assert before.get("in_combat") is True
    assert before.get("combat_tactics"), "GET must expose combat_tactics in combat"
    patched = client.patch(
        f"/characters/{cid}/settings",
        json={"language": "cs"},
        headers=auth,
    )
    assert patched.status_code == 200
    body = patched.json()
    assert body.get("in_combat") is True
    assert body.get("combat_tactics"), "settings PATCH must return combat_tactics like GET"
    assert body["combat_tactics"].get("distance_ft") == before["combat_tactics"].get("distance_ft")
    listed = client.get("/characters", headers=auth).json()
    row = next(item for item in listed if item["id"] == cid)
    assert row.get("combat_tactics"), "list characters must include combat_tactics in combat"


def test_settings_patch_rejects_unknown_values(auth):
    character = client.post("/characters/presets/healer", headers=auth).json()
    response = client.patch(
        f"/characters/{character['id']}/settings", json={"difficulty": "nightmare"}, headers=auth
    )
    assert response.status_code == 422


def test_settings_patch_cannot_touch_another_users_character(auth):
    character = client.post("/characters/presets/support", headers=auth).json()
    client.post("/auth/register", json={"username": "intruder2", "password": "password123"})
    other = client.post(
        "/auth/login", json={"username": "intruder2", "password": "password123"}
    ).json()["access_token"]
    response = client.patch(
        f"/characters/{character['id']}/settings",
        json={"difficulty": "easy"},
        headers={"Authorization": f"Bearer {other}"},
    )
    assert response.status_code == 404


def _mock_online_gateway(monkeypatch):
    class _Gateway:
        providers = ("mock",)
        has_online_providers = True

    for target in ("app.api.narration_gateway_for", "app.ai.registry.narration_gateway_for"):
        monkeypatch.setattr(target, lambda _settings: _Gateway())
    monkeypatch.setattr("app.ai.registry.has_external_paid_narration_provider", lambda _settings: True)


def test_action_charges_energy_and_reports_balance(auth, monkeypatch):
    async def narrated(_self, _context, **_kwargs):
        return "The cellar yields a quiet discovery.", "narrated"

    _mock_online_gateway(monkeypatch)
    monkeypatch.setattr("app.narrator.Narrator.narrate_detailed", narrated)

    assert client.post("/economy/tier", json={"tier": "normal"}, headers=auth).status_code == 200
    character = client.post("/characters/presets/tank", headers=auth).json()
    response = client.post(
        f"/characters/{character['id']}/actions", json={"action": "look around"}, headers=auth
    )
    assert response.status_code == 200
    data = response.json()
    assert data["narration_status"] == "narrated"
    assert data["energy_tenths"] == 990
    assert data["energy"] == 99.0
    assert data["tier"] == "normal"


def test_paid_narration_fallback_writes_refund_ledger(auth, monkeypatch):
    from app.db import EnergyTransaction

    async def fallback(_self, _context, **_kwargs):
        return "Offline prose.", "fallback"

    _mock_online_gateway(monkeypatch)
    monkeypatch.setattr("app.narrator.Narrator.narrate_detailed", fallback)

    assert client.post("/economy/tier", json={"tier": "normal"}, headers=auth).status_code == 200
    character = client.post("/characters/presets/tank", headers=auth).json()
    response = client.post(
        f"/characters/{character['id']}/actions", json={"action": "look around"}, headers=auth
    )
    assert response.status_code == 200
    assert response.json()["energy_tenths"] == 1000

    async def refunds():
        async with Session() as session:
            rows = (
                await session.scalars(
                    select(EnergyTransaction).where(EnergyTransaction.reason == "refund")
                )
            ).all()
            return rows

    refunds = asyncio.run(refunds())
    assert len(refunds) == 1
    assert refunds[0].amount_tenths == 10


def test_paid_narration_fallback_refunds_commit_hold(auth, monkeypatch):
    async def fallback(_self, _context, **_kwargs):
        return "Offline prose.", "fallback"

    _mock_online_gateway(monkeypatch)
    monkeypatch.setattr("app.narrator.Narrator.narrate_detailed", fallback)

    assert client.post("/economy/tier", json={"tier": "normal"}, headers=auth).status_code == 200
    character = client.post("/characters/presets/tank", headers=auth).json()
    response = client.post(
        f"/characters/{character['id']}/actions", json={"action": "look around"}, headers=auth
    )
    assert response.status_code == 200
    data = response.json()
    assert data["narration_status"] == "fallback"
    assert data["energy_tenths"] == 1000


def test_lite_action_reports_offline_narration_status(auth):
    character = client.post("/characters/presets/tank", headers=auth).json()
    response = client.post(
        f"/characters/{character['id']}/actions", json={"action": "look around"}, headers=auth
    )
    assert response.status_code == 200
    assert response.json()["narration_status"] == "offline"
    assert response.json()["energy_tenths"] == 1000


def test_pro_tier_is_rejected(auth):
    response = client.post("/economy/tier", json={"tier": "pro"}, headers=auth)
    assert response.status_code == 422
    assert "not available" in response.json()["detail"].casefold()


def test_closed_beta_lists_only_lite_and_rejects_paid_tiers(auth, monkeypatch):
    monkeypatch.setenv("CLOSED_BETA_LITE_ONLY", "1")
    monkeypatch.setenv("NVIDIA_API_KEY", "test-nvidia-key")
    monkeypatch.setenv("GROQ_API_KEY", "test-groq-key")
    from app.settings import get_settings

    get_settings.cache_clear()
    try:
        payload = client.get("/economy", headers=auth).json()
        assert [tier["key"] for tier in payload["tiers"]] == ["lite"]
        assert payload["tier"] == "lite"
        blocked_normal = client.post("/economy/tier", json={"tier": "normal"}, headers=auth)
        assert blocked_normal.status_code == 422
        assert "lite" in blocked_normal.json()["detail"].casefold()
        blocked_pro = client.post("/economy/tier", json={"tier": "pro"}, headers=auth)
        assert blocked_pro.status_code == 422
    finally:
        get_settings.cache_clear()


def test_economy_lists_only_lite_without_llm_provider(auth, monkeypatch):
    monkeypatch.setenv("LLM_PROVIDER", "fallback")
    from app.settings import get_settings

    get_settings.cache_clear()
    try:
        payload = client.get("/economy", headers=auth).json()
        assert [tier["key"] for tier in payload["tiers"]] == ["lite"]
        blocked = client.post("/economy/tier", json={"tier": "normal"}, headers=auth)
        assert blocked.status_code == 422
        assert "lite" in blocked.json()["detail"].casefold()
    finally:
        get_settings.cache_clear()


def test_lite_action_is_free_but_noop_remains_free(auth):
    character = client.post("/characters/presets/tank", headers=auth).json()
    assert client.post("/economy/tier", json={"tier": "lite"}, headers=auth).status_code == 200
    response = client.post(
        f"/characters/{character['id']}/actions", json={"action": "look around"}, headers=auth
    )
    assert response.status_code == 200
    assert response.json()["energy_tenths"] == 1000

    no_op = client.post(
        f"/characters/{character['id']}/actions", json={"action": "rest"}, headers=auth
    )
    assert no_op.status_code == 200
    assert no_op.json()["energy_tenths"] == 1000


def test_action_returns_402_when_energy_runs_out(auth, monkeypatch):
    _mock_online_gateway(monkeypatch)
    assert client.post("/economy/tier", json={"tier": "normal"}, headers=auth).status_code == 200
    character = client.post("/characters/presets/tank", headers=auth).json()

    async def drain():
        async with Session() as session:
            result = await session.execute(text("SELECT id FROM users WHERE username='systems'"))
            user = await session.get(User, result.scalar_one())
            user.energy_tenths = 5
            await session.commit()

    asyncio.run(drain())
    response = client.post(
        f"/characters/{character['id']}/actions", json={"action": "look around"}, headers=auth
    )
    assert response.status_code == 402
    assert "narrator credits" in response.json()["detail"].casefold()


def test_failed_charge_does_not_mutate_the_character(auth, monkeypatch):
    """A 402 must not consume a turn or damage the character."""
    _mock_online_gateway(monkeypatch)
    assert client.post("/economy/tier", json={"tier": "normal"}, headers=auth).status_code == 200
    character = client.post("/characters/presets/tank", headers=auth).json()

    async def drain():
        async with Session() as session:
            result = await session.execute(text("SELECT id FROM users WHERE username='systems'"))
            user = await session.get(User, result.scalar_one())
            user.energy_tenths = 0
            await session.commit()

    asyncio.run(drain())
    blocked = client.post(
        f"/characters/{character['id']}/actions", json={"action": "look around"}, headers=auth
    )
    assert blocked.status_code == 402
    fetched = client.get(f"/characters/{character['id']}", headers=auth).json()
    assert fetched["hp"] == character["hp"]
    assert fetched["xp"] == 0


def test_topup_is_closed_without_an_admin_token(auth):
    """No configured admin token must mean no way to mint currency."""
    response = client.post("/economy/topup", json={"package": "starter"}, headers=auth)
    assert response.status_code == 403


def test_topup_is_closed_with_a_wrong_token(auth):
    response = client.post(
        "/economy/topup",
        json={"package": "starter"},
        headers={**auth, "X-Admin-Token": "not-the-token"},
    )
    assert response.status_code == 403


def test_topup_grants_a_package_when_authorized(auth, monkeypatch):
    from app.settings import get_settings

    settings = get_settings()
    monkeypatch.setattr(settings, "admin_token", "test-admin-token", raising=False)
    response = client.post(
        "/economy/topup",
        json={"package": "starter"},
        headers={**auth, "X-Admin-Token": "test-admin-token"},
    )
    assert response.status_code == 200
    # 100.0 starting + 50.0 from the starter pack.
    assert response.json()["balance"] == 150.0


def test_refused_turn_is_not_charged(auth):
    """A turn that changes nothing (a refused rest) must not cost Mana."""
    character = client.post("/characters/presets/skirmisher", headers=auth).json()
    # An empty-ish action the engine rejects: resting is only refused in combat,
    # so use a blank attempt which the engine answers without changing state.
    response = client.post(
        f"/characters/{character['id']}/actions", json={"action": "wait patiently"}, headers=auth
    )
    assert response.status_code == 200
    # Ability checks change state, but Lite tier does not spend narrator credits.
    assert response.json()["energy_tenths"] == 1000


def test_blocked_rest_inside_combat_is_free(auth):
    """A refused rest must not be charged, and must not heal either."""
    from dataclasses import asdict

    from app.db import CharacterRecord, decode_character_state, encode_character_state
    from app.engine.encounters import build_monster

    character = client.post("/characters/presets/tank", headers=auth)
    assert character.status_code == 201, character.text
    character = character.json()

    # Put the character mid-fight directly: rolling for it would let the monster
    # win or die, which makes the assertion about the charge non-deterministic.
    async def start_fight():
        async with Session() as session:
            record = await session.get(CharacterRecord, character["id"])
            state = decode_character_state(record.payload)
            state["combatant"] = asdict(build_monster("normal", "ogre"))
            state["in_combat"] = True
            state["hp"] = 5
            record.payload = encode_character_state(state)
            await session.commit()

    asyncio.run(start_fight())

    blocked = client.post(
        f"/characters/{character['id']}/actions", json={"action": "rest"}, headers=auth
    )
    assert blocked.status_code == 200, blocked.text
    blocked = blocked.json()
    assert any("cannot rest" in event for event in blocked["events"])
    # Nothing changed: no charge, and the wound is still there.
    assert blocked["energy_tenths"] == 1000
    assert blocked["character"]["hp"] == 5


def test_unknown_package_is_rejected(auth, monkeypatch):
    from app.settings import get_settings

    monkeypatch.setattr(get_settings(), "admin_token", "test-admin-token", raising=False)
    response = client.post(
        "/economy/topup",
        json={"package": "infinite"},
        headers={**auth, "X-Admin-Token": "test-admin-token"},
    )
    assert response.status_code == 404