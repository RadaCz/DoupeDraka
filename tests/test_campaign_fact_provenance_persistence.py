"""DM-3.2 — persisted campaign fact provenance in commit_action_turn."""

from __future__ import annotations

import asyncio
import uuid
from dataclasses import asdict

import pytest
from fastapi.testclient import TestClient

from app.api import app
from app.campaign_facts import CampaignFact, record_campaign_fact
from app.db import CharacterRecord, EventRecord, Session, decode_character_state, encode_character_state, init_db
from app.engine.equipment import load_character_state
from app.engine.models import TurnResult

client = TestClient(app)

TABLES = ("action_receipts", "energy_transactions", "api_keys", "events", "characters", "users")


@pytest.fixture
def setup_db():
    asyncio.run(init_db())
    yield
    import sqlalchemy

    async def cleanup():
        async with Session() as session:
            for table in TABLES:
                await session.execute(sqlalchemy.text(f"DELETE FROM {table}"))
            await session.commit()

    asyncio.run(cleanup())


@pytest.fixture
def auth(setup_db):
    name = f"prov_{uuid.uuid4().hex[:8]}"
    client.post("/auth/register", json={"username": name, "password": "password123"})
    token = client.post("/auth/login", json={"username": name, "password": "password123"}).json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def _create_character(auth_headers: dict[str, str]) -> str:
    created = client.post("/characters/presets/tank", headers=auth_headers)
    assert created.status_code == 201, created.text
    return created.json()["id"]


def _set_character_state(
    character_id: str,
    *,
    location: str | None = None,
    quest_flags: dict[str, bool] | None = None,
) -> None:
    async def patch():
        async with Session() as session:
            row = await session.get(CharacterRecord, character_id)
            assert row is not None
            hero = load_character_state(decode_character_state(row.payload))
            if location is not None:
                hero.location = location
            if quest_flags:
                hero.quest_flags.update(quest_flags)
            row.payload = encode_character_state(asdict(hero))
            await session.commit()

    asyncio.run(patch())


def _load_character_record(character_id: str) -> CharacterRecord:
    async def fetch():
        async with Session() as session:
            row = await session.get(CharacterRecord, character_id)
            assert row is not None
            return row

    return asyncio.run(fetch())


def _events_for_character(character_id: str, *, action: str | None = None) -> list[EventRecord]:
    async def fetch():
        async with Session() as session:
            query = EventRecord.__table__.select().where(EventRecord.character_id == character_id)
            if action is not None:
                query = query.where(EventRecord.action == action)
            query = query.order_by(EventRecord.id.asc())
            rows = (await session.execute(query)).all()
            ids = [row[0] for row in rows]
            records: list[EventRecord] = []
            for event_id in ids:
                rec = await session.get(EventRecord, event_id)
                assert rec is not None
                records.append(rec)
            return records

    return asyncio.run(fetch())


def test_fact_gets_real_event_id_and_persists_immediately(auth):
    char_id = _create_character(auth)
    _set_character_state(char_id, location="The Shrine of the Forgotten", quest_flags={"mc_altar_seen": False})

    response = client.post(f"/characters/{char_id}/actions", headers=auth, json={"action": "respect the altar"})
    assert response.status_code == 200, response.text

    events = _events_for_character(char_id, action="respect the altar")
    assert len(events) == 1
    event_id = events[0].id

    row = _load_character_record(char_id)
    payload = decode_character_state(row.payload)
    reloaded = load_character_state(payload)
    fact = next((f for f in reloaded.campaign_facts if f.get("fact_id") == "moral:caldus:respected_altar"), None)
    assert fact is not None
    assert fact.get("source_event_id") == event_id


def test_legacy_turn_zero_fact_remains_unstamped(auth):
    char_id = _create_character(auth)
    _set_character_state(char_id, quest_flags={"mc_respected_altar": True})

    # load/save once so legacy backfill is materialized with created_turn=0
    row = _load_character_record(char_id)
    hero = load_character_state(decode_character_state(row.payload))
    assert any(f.get("fact_id") == "moral:caldus:respected_altar" for f in hero.campaign_facts)

    response = client.post(f"/characters/{char_id}/actions", headers=auth, json={"action": "look around"})
    assert response.status_code == 200, response.text

    row2 = _load_character_record(char_id)
    hero2 = load_character_state(decode_character_state(row2.payload))
    fact = next(f for f in hero2.campaign_facts if f.get("fact_id") == "moral:caldus:respected_altar")
    assert fact.get("created_turn") == 0
    assert fact.get("source_event_id") in (None, 0, "")


def test_multiple_facts_same_turn_get_same_event_id(auth, monkeypatch):
    char_id = _create_character(auth)
    import app.api as api_mod

    original = api_mod.game.resolve_action

    def fake_resolve(character, action, monster):
        if action == "fact burst":
            record_campaign_fact(
                character,
                CampaignFact(
                    fact_id="test:burst:one",
                    kind="test",
                    subject_id="hero",
                    predicate="burst_one",
                ),
            )
            record_campaign_fact(
                character,
                CampaignFact(
                    fact_id="test:burst:two",
                    kind="test",
                    subject_id="hero",
                    predicate="burst_two",
                ),
            )
            return TurnResult(action, ["Burst of canonical facts."], True), monster
        return original(character, action, monster)

    monkeypatch.setattr(api_mod.game, "resolve_action", fake_resolve)
    response = client.post(f"/characters/{char_id}/actions", headers=auth, json={"action": "fact burst"})
    assert response.status_code == 200, response.text

    event = _events_for_character(char_id, action="fact burst")[0]
    hero = load_character_state(decode_character_state(_load_character_record(char_id).payload))
    ids = {"test:burst:one", "test:burst:two"}
    rows = [f for f in hero.campaign_facts if f.get("fact_id") in ids]
    assert len(rows) == 2
    assert {f.get("source_event_id") for f in rows} == {event.id}


def test_version_conflict_rolls_back_orphan_event(auth, monkeypatch):
    char_id = _create_character(auth)
    import app.director.interpret as interpret_mod
    from app.director.models import StructuredActionProposal

    bumped = {"done": False}
    original_interpret = interpret_mod.interpret_player_text

    async def flaky_interpret(*args, **kwargs):
        proposal = await original_interpret(*args, **kwargs)
        if not bumped["done"]:
            bumped["done"] = True

            async with Session() as session:
                row = await session.get(CharacterRecord, char_id)
                assert row is not None
                row.version += 1
                await session.commit()
        # Ensure the action itself is accepted and state-changing enough for an event.
        if proposal.kind == "unsupported":
            return StructuredActionProposal(kind="normalized", action_text="look around")
        return proposal

    monkeypatch.setattr(interpret_mod, "interpret_player_text", flaky_interpret)

    response = client.post(f"/characters/{char_id}/actions", headers=auth, json={"action": "look around"})
    assert response.status_code == 200, response.text
    # First attempt conflicted and rolled back; only the successful retry persists an event.
    events = _events_for_character(char_id, action="look around")
    assert len(events) == 1


def test_idempotency_replay_keeps_original_provenance(auth):
    char_id = _create_character(auth)
    _set_character_state(char_id, location="The Shrine of the Forgotten", quest_flags={"mc_altar_seen": False})
    key = uuid.uuid4().hex
    headers = {**auth, "Idempotency-Key": key}

    first = client.post(f"/characters/{char_id}/actions", headers=headers, json={"action": "respect the altar"})
    assert first.status_code == 200, first.text
    second = client.post(f"/characters/{char_id}/actions", headers=headers, json={"action": "respect the altar"})
    assert second.status_code == 200, second.text

    events = _events_for_character(char_id, action="respect the altar")
    assert len(events) == 1
    hero = load_character_state(decode_character_state(_load_character_record(char_id).payload))
    fact = next(f for f in hero.campaign_facts if f.get("fact_id") == "moral:caldus:respected_altar")
    assert fact.get("source_event_id") == events[0].id
