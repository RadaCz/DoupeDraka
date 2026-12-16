"""DM-1 scene-aware interpretation — validator, Lite, API hook."""

import asyncio
from unittest.mock import AsyncMock, patch

import pytest
from fastapi.testclient import TestClient

from app.api import app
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
def auth():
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


def _travel_to_shrine(auth, cid: str) -> None:
    for action in (
        "travel to The Sunken Corridor",
        "travel to The Shrine of the Forgotten",
    ):
        r = client.post(f"/characters/{cid}/actions", headers=auth, json={"action": action})
        assert r.status_code == 200, action


def test_lite_czech_caldus_bell_maps_to_shrine_quest():
    _, hero = _hero(SHRINE)
    pkg = build_scene_package(hero)
    assert pkg
    proposal = lite_interpret("Chci se Calduse zeptat, co ví o ukradeném zvonu.", pkg)
    assert proposal is not None
    assert proposal.interaction_id == "shrine.talk_caldus_bell"
    assert "talk to Caldus" in (proposal.normalized_action or "")


def test_lite_market_nib_bell_requires_quest_accepted():
    _, hero = _hero("The Goblin Market")
    hero.quest_flags["bell_quest_accepted"] = True
    pkg = build_scene_package(hero)
    proposal = lite_interpret("Zeptám se Niba, jestli mi zvon neprodá.", pkg)
    assert proposal and proposal.interaction_id == "market.ask_nib_bell"


def test_lite_listen_for_movement_is_narrative_not_unsupported():
    _, hero = _hero(SHRINE)
    pkg = build_scene_package(hero)
    proposal = lite_interpret("listen for movement", pkg)
    assert proposal is not None
    assert proposal.narrative_only
    assert not proposal.unsupported


def test_lite_clarification_when_two_interactions_match():
    _, hero = _hero("The Bandit Camp")
    pkg = build_scene_package(hero)
    assert "bandit.sneak_sentries" in {i["interaction_id"] for i in pkg["interactions"]}
    assert "bandit.bluff_captain" in {i["interaction_id"] for i in pkg["interactions"]}

    with patch(
        "app.director.lite_interpreter.match_interaction_ids",
        return_value=[("bandit.sneak_sentries", 0.9), ("bandit.bluff_captain", 0.9)],
    ):
        proposal = lite_interpret("ambiguous bandit approach", pkg)
    assert proposal and proposal.needs_clarification
    assert proposal.clarification_question


def test_lite_clarification_is_czech_when_language_cs():
    _, hero = _hero("The Bandit Camp")
    pkg = build_scene_package(hero)
    with patch(
        "app.director.lite_interpreter.match_interaction_ids",
        return_value=[("bandit.sneak_sentries", 0.9), ("bandit.bluff_captain", 0.9)],
    ):
        proposal = lite_interpret("ambiguous bandit approach", pkg, language="cs")
    assert proposal and proposal.needs_clarification
    assert proposal.clarification_question
    assert proposal.clarification_question.startswith("Které z toho myslíš:")


@pytest.mark.parametrize(
    "location,flags,phrase,expected_id",
    [
        ("The Whispering Cellar", {}, "Co je to za kamennou desku?", "cellar.inspect_panel"),
        (
            "The Whispering Cellar",
            {"cellar_panel_marked": True},
            "Zkusím otevřít panel",
            "cellar.panel_force",
        ),
        ("The Sunken Corridor", {}, "Zeptám se Mary na nebezpečí ve vodě", "corridor.talk_mara"),
        ("The Bandit Camp", {}, "Přesvědčím velitele, že jsem spojenec", "bandit.bluff_captain"),
        (
            SHRINE,
            {"disc_clue_shrine_of_the_forgotten": True},
            "Zeptám se Calduse na zelenou ruku",
            "shrine.ask_green_hand",
        ),
    ],
)
def test_lite_natural_czech_vertical_slice(location, flags, phrase, expected_id):
    _, hero = _hero(location)
    hero.quest_flags.update(flags)
    pkg = build_scene_package(hero)
    assert pkg
    proposal = lite_interpret(phrase, pkg, language="cs")
    assert proposal is not None
    assert proposal.interaction_id == expected_id


@pytest.mark.asyncio
async def test_interpret_czech_clarification_reaches_player_message():
    _, hero = _hero("The Bandit Camp")
    with patch(
        "app.director.lite_interpreter.match_interaction_ids",
        return_value=[("bandit.sneak_sentries", 0.9), ("bandit.bluff_captain", 0.9)],
    ):
        result = await interpret_player_text(
            "ambiguous bandit approach",
            hero,
            narration_tier="lite",
            settings=get_settings(),
            language="cs",
        )
    assert result.kind == "clarification"
    assert result.player_message.startswith("Které z toho myslíš:")


@pytest.mark.asyncio
async def test_interpret_listen_for_movement_returns_narrative_kind():
    _, hero = _hero(SHRINE)
    result = await interpret_player_text(
        "listen for movement",
        hero,
        narration_tier="lite",
        settings=get_settings(),
    )
    assert result.kind == "narrative"
    assert result.player_message
    assert "listen for movement" in result.player_message or "You try" in result.player_message


def test_narrative_api_leaves_game_state_and_journals(auth):
    created = client.post("/characters/presets/tank", headers=auth).json()
    cid = created["id"]
    before = client.get(f"/characters/{cid}", headers=auth).json()
    assert "Whispering Cellar" in before["location"]
    flags_before = dict(before.get("quest_flags") or {})
    resp = client.post(
        f"/characters/{cid}/actions",
        headers=auth,
        json={"action": "listen for movement"},
    )
    assert resp.status_code == 200
    body = resp.json()
    assert (body.get("resolution") or {}).get("dm_interpretation") == "narrative"
    assert body.get("events")
    after = client.get(f"/characters/{cid}", headers=auth).json()
    assert after.get("quest_flags") == flags_before
    assert after.get("hp") == before.get("hp")
    assert after.get("location") == before.get("location")
    journal = client.get(f"/characters/{cid}/events?limit=5", headers=auth).json()
    assert any(row.get("action") == "listen for movement" for row in journal)


def test_unsupported_api_leaves_quest_flags(auth):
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
    journal = client.get(f"/characters/{cid}/events?limit=5", headers=auth).json()
    assert not any("summon a dragon" in (row.get("action") or "") for row in journal)


def test_clarification_api_no_journal(auth):
    created = client.post("/characters/presets/tank", headers=auth).json()
    cid = created["id"]
    _travel_to_shrine(auth, cid)
    with patch(
        "app.director.interpret.lite_interpret",
        return_value=StructuredActionProposal(
            interaction_id=None,
            normalized_action="maybe two things",
            needs_clarification=True,
            clarification_question="Which one?",
        ),
    ):
        resp = client.post(
            f"/characters/{cid}/actions",
            headers=auth,
            json={"action": "maybe two things"},
        )
    assert resp.status_code == 200
    assert resp.json().get("resolution", {}).get("dm_interpretation") == "clarification"
    journal = client.get(f"/characters/{cid}/events?limit=3", headers=auth).json()
    assert not any(row.get("action") == "maybe two things" for row in journal)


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


def test_acolyte_shelter_runs_engine_not_narrative_stub():
    client.post("/auth/register", json={"username": "dm1_acolyte", "password": "password123"})
    token = client.post(
        "/auth/login", json={"username": "dm1_acolyte", "password": "password123"}
    ).json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    created = client.post(
        "/characters",
        headers=headers,
        json={
            "name": "Acolyte",
            "race": "human",
            "character_class": "cleric",
            "background": "acolyte",
            "class_skills": ["History", "Persuasion"],
            "abilities": {
                "strength": 10,
                "dexterity": 10,
                "constitution": 14,
                "intelligence": 12,
                "wisdom": 15,
                "charisma": 10,
            },
        },
    ).json()
    cid = created["id"]
    for action in (
        "travel to The Sunken Corridor",
        "travel to The Shrine of the Forgotten",
    ):
        client.post(f"/characters/{cid}/actions", headers=headers, json={"action": action})
    resp = client.post(
        f"/characters/{cid}/actions",
        headers=headers,
        json={"action": "seek shelter of the faithful"},
    )
    assert resp.status_code == 200
    body = resp.json()
    assert (body.get("resolution") or {}).get("dm_interpretation") != "narrative"
    state = client.get(f"/characters/{cid}", headers=headers).json()
    assert state["quest_flags"].get("bg_acolyte_shelter_used")
    assert state["quest_flags"].get("acolyte_shrine_sanctuary_lore")


def test_nl_caldus_sets_bell_quest_accepted(auth):
    created = client.post("/characters/presets/tank", headers=auth).json()
    cid = created["id"]
    _travel_to_shrine(auth, cid)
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
async def test_normal_llm_narrative_only(monkeypatch):
    _, hero = _hero(SHRINE)

    async def _narrative(*_a, **_k):
        return StructuredActionProposal(
            interaction_id=None,
            normalized_action="listen for movement",
            narrative_only=True,
            narrative_hint="You listen; the shrine air is still.",
        )

    monkeypatch.setattr("app.director.interpret.lite_interpret", lambda *_a, **_k: None)
    monkeypatch.setattr("app.director.interpret.interpret_with_llm", _narrative)
    result = await interpret_player_text(
        "listen for movement",
        hero,
        narration_tier="normal",
        settings=get_settings(),
    )
    assert result.kind == "narrative"
    assert "still" in result.player_message.lower()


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
async def test_ability_score_choice_bypasses_scene_and_narration_models(monkeypatch):
    _, hero = _hero(SHRINE)

    def unexpected_interpretation(*_args, **_kwargs):
        raise AssertionError("A structured level-up choice must go straight to the engine")

    monkeypatch.setattr("app.director.interpret.lite_interpret", unexpected_interpretation)
    monkeypatch.setattr("app.director.interpret.interpret_with_llm", unexpected_interpretation)
    result = await interpret_player_text(
        "Improve Wisdom by 2",
        hero,
        narration_tier="normal",
        settings=get_settings(),
    )

    assert result.kind == "passthrough"
    assert result.action_text == "Improve Wisdom by 2"


def test_vault_free_prisoner_nl_with_hazard():
    _, hero = _hero("The Vault of Echoes")
    hero.quest_flags[VAULT_HAZARD_FLAG] = True
    pkg = build_scene_package(hero)
    proposal = lite_interpret("Chci osvobodit vězně.", pkg)
    assert proposal and proposal.interaction_id == "vault.free_prisoner"


def test_engine_unknown_command_is_czech_when_language_cs():
    game, hero = _hero("The Whispering Cellar")
    hero.narration_language = "cs"
    result, _ = game.resolve_action(hero, "do the impossible xyzzy ritual", None)
    assert result.events
    assert "příkaz" in result.events[0]
    assert (result.resolution or {}).get("reason_code") == "unknown_command"
    assert result.state_changed is False
    hero.narration_language = "en"
    result_en, _ = game.resolve_action(hero, "do the impossible xyzzy ritual", None)
    assert "does not understand" in result_en.events[0]
    assert (result_en.resolution or {}).get("reason_code") == "unknown_command"
    assert result_en.state_changed is False
