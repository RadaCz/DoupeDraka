"""DM-1 scene-aware interpretation — validator, Lite, API hook."""

import asyncio
from unittest.mock import AsyncMock, patch

import pytest
from fastapi.testclient import TestClient

from app.api import app
from app.db import init_db
from app.director.chapter_one_scenes import SHRINE
from app.director.interpret import interpret_player_text
from app.director.lite_interpreter import lite_interpret
from app.director.normal_interpreter import interpret_with_llm
from app.director.models import StructuredActionProposal
from app.director.scene_package import build_scene_package
from app.director.validator import validate_proposal
from app.engine.combat_effects import VAULT_HAZARD_FLAG
from app.engine.service import GameEngine
from app.settings import get_settings

client = TestClient(app)


@pytest.fixture
def setup_db():
    asyncio.run(init_db())
    yield


@pytest.fixture
def auth(setup_db):
    client.post("/auth/register", json={"username": "dm1_user", "password": "password123"})
    token = client.post(
        "/auth/login", json={"username": "dm1_user", "password": "password123"}
    ).json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def _hero(location: str):
    game = GameEngine()
    hero = game.create_character(1, "Hero", "human", "fighter")
    hero.location = location
    return game, hero


@pytest.mark.asyncio
async def test_lite_czech_caldus_bell_maps_to_shrine_quest():
    _, hero = _hero(SHRINE)
    pkg = build_scene_package(hero)
    assert pkg
    proposal = lite_interpret("Chci se Calduse zeptat, co ví o ukradeném zvonu.", pkg)
    assert proposal is not None
    assert proposal.interaction_id == "shrine.talk_caldus_bell"
    assert "talk to Caldus" in (proposal.normalized_action or "")


@pytest.mark.asyncio
async def test_lite_market_nib_bell_requires_quest_accepted():
    _, hero = _hero("The Goblin Market")
    hero.quest_flags["bell_quest_accepted"] = True
    pkg = build_scene_package(hero)
    proposal = lite_interpret("Zeptám se Niba, jestli mi zvon neprodá.", pkg)
    assert proposal and proposal.interaction_id == "market.ask_nib_bell"


def test_lite_clarification_when_two_interactions_match():
    _, hero = _hero("The Bandit Camp")
    pkg = build_scene_package(hero)
    assert "bandit.sneak_sentries" in {i["interaction_id"] for i in pkg["interactions"]}
    assert "bandit.bluff_captain" in {i["interaction_id"] for i in pkg["interactions"]}

    class _DualMatch:
        @staticmethod
        def search(_self, _text):
            return True

    with patch(
        "app.director.lite_interpreter.match_interaction_ids",
        return_value=[("bandit.sneak_sentries", 0.9), ("bandit.bluff_captain", 0.9)],
    ):
        proposal = lite_interpret("ambiguous bandit approach", pkg)
    assert proposal and proposal.needs_clarification
    assert proposal.clarification_question


@pytest.mark.asyncio
async def test_unsupported_api_leaves_quest_flags(auth):
    created = client.post("/characters/presets/tank", headers=auth).json()
    cid = created["id"]
    last_action = None
    for action in (
        "travel to The Sunken Corridor",
        "travel to The Shrine of the Forgotten",
    ):
        last_action = client.post(f"/characters/{cid}/actions", headers=auth, json={"action": action})
    assert last_action is not None
    energy_before = last_action.json().get("energy_tenths")
    before = client.get(f"/characters/{cid}", headers=auth).json()
    flags_before = dict(before.get("quest_flags") or {})
    resp = client.post(
        f"/characters/{cid}/actions",
        headers=auth,
        json={"action": "summon a dragon to eat the shrine"},
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body.get("events")
    assert body.get("resolution", {}).get("dm_interpretation") == "unsupported"
    assert body.get("energy_tenths") == energy_before
    after = client.get(f"/characters/{cid}", headers=auth).json()
    assert after.get("quest_flags") == flags_before
    assert after.get("hp") == before.get("hp")
    assert after.get("location") == before.get("location")
    assert after.get("inventory") == before.get("inventory")
    assert after.get("xp") == before.get("xp")


def test_normal_interpreter_uses_configured_provider_chain(monkeypatch):
    calls: list[str] = []

    class _FakeProvider:
        async def complete(self, _request):
            calls.append("fake")
            return '{"interaction_id":"shrine.talk_caldus_bell","confidence":0.9,"needs_clarification":false,"clarification_question":null}'

    class _FakeNamed:
        name = "FakeTest"
        provider = _FakeProvider()

        async def complete(self, request):
            return await self.provider.complete(request)

    class _FakeGateway:
        has_online_providers = True
        providers = [_FakeNamed()]

    monkeypatch.setattr(
        "app.director.normal_interpreter.narration_gateway_for",
        lambda _settings: _FakeGateway(),
    )
    _, hero = _hero(SHRINE)
    pkg = build_scene_package(hero)
    assert pkg
    proposal = asyncio.run(
        interpret_with_llm("ask caldus", pkg, settings=get_settings())
    )
    assert proposal and proposal.interaction_id == "shrine.talk_caldus_bell"
    assert calls == ["fake"]


@pytest.mark.asyncio
async def test_nl_caldus_sets_bell_quest_accepted(auth):
    created = client.post("/characters/presets/tank", headers=auth).json()
    cid = created["id"]
    for action in (
        "travel to The Sunken Corridor",
        "travel to The Shrine of the Forgotten",
    ):
        r = client.post(f"/characters/{cid}/actions", headers=auth, json={"action": action})
        assert r.status_code == 200, action
    state_loc = client.get(f"/characters/{cid}", headers=auth).json()["location"]
    assert state_loc == SHRINE
    resp = client.post(
        f"/characters/{cid}/actions",
        headers=auth,
        json={"action": "promluvím s Caldusem o ukradeném zvonu"},
    )
    assert resp.status_code == 200
    state = client.get(f"/characters/{cid}", headers=auth).json()
    assert state["quest_flags"].get("bell_quest_accepted")


def test_validator_rejects_unknown_interaction_id():
    _, hero = _hero(SHRINE)
    pkg = build_scene_package(hero)
    bad = StructuredActionProposal(
        interaction_id="fake.interaction",
        normalized_action="fake",
        confidence=0.9,
    )
    fixed = validate_proposal(bad, pkg, hero)
    assert fixed.unsupported


@pytest.mark.asyncio
async def test_canonical_attack_passthrough_without_alias():
    _, hero = _hero(SHRINE)
    result = await interpret_player_text(
        "rest",
        hero,
        narration_tier="normal",
        settings=get_settings(),
    )
    assert result.kind == "passthrough"


@pytest.mark.asyncio
async def test_normal_llm_malformed_json_falls_back(monkeypatch):
    _, hero = _hero(SHRINE)

    async def _bad(*_a, **_k):
        return None

    monkeypatch.setattr("app.director.interpret.interpret_with_llm", _bad)
    result = await interpret_player_text(
        "zeptám se Calduse na zvon",
        hero,
        narration_tier="normal",
        settings=get_settings(),
    )
    assert result.kind == "normalized"


@pytest.mark.asyncio
async def test_normal_llm_fallback_to_lite(monkeypatch):
    _, hero = _hero(SHRINE)
    monkeypatch.setattr(
        "app.director.interpret.interpret_with_llm",
        AsyncMock(return_value=None),
    )
    result = await interpret_player_text(
        "zeptám se Calduse na zvon",
        hero,
        narration_tier="normal",
        settings=get_settings(),
    )
    assert result.kind == "normalized"
    assert result.action_text


@pytest.mark.asyncio
async def test_lite_never_calls_llm(monkeypatch):
    mock = AsyncMock(return_value=None)
    monkeypatch.setattr("app.director.interpret.interpret_with_llm", mock)
    _, hero = _hero(SHRINE)
    await interpret_player_text(
        "zeptám se Calduse na zvon",
        hero,
        narration_tier="lite",
        settings=get_settings(),
    )
    mock.assert_not_called()


@pytest.mark.asyncio
async def test_vault_free_prisoner_nl_with_hazard():
    _, hero = _hero("The Vault of Echoes")
    hero.quest_flags[VAULT_HAZARD_FLAG] = True
    pkg = build_scene_package(hero)
    proposal = lite_interpret("Chci osvobodit vězně.", pkg)
    assert proposal and proposal.interaction_id == "vault.free_prisoner"