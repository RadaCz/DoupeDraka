"""Privacy policy surface and self-service game-data deletion."""

import asyncio

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select, text

from app.api import app
from app.db import (
    AnalyticsEvent,
    CharacterRecord,
    EventRecord,
    Session,
    init_db,
)

client = TestClient(app)


@pytest.fixture
def setup_db():
    asyncio.run(init_db())
    yield
    async def cleanup():
        async with Session() as session:
            for table in (
                "action_receipts",
                "analytics_events",
                "energy_transactions",
                "api_keys",
                "events",
                "characters",
                "users",
            ):
                await session.execute(text(f"DELETE FROM {table}"))
            await session.commit()

    asyncio.run(cleanup())


@pytest.fixture
def auth(setup_db):
    client.post("/auth/register", json={"username": "privacy_user", "password": "password123"})
    token = client.post(
        "/auth/login",
        json={"username": "privacy_user", "password": "password123"},
    ).json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def _create_hero(auth, name: str = "Hero One") -> str:
    response = client.post(
        "/characters",
        headers={**auth, "Content-Type": "application/json"},
        json={"name": name, "race": "human", "character_class": "fighter"},
    )
    assert response.status_code == 201
    return response.json()["id"]


def test_privacy_policy_is_public_bilingual_draft(setup_db):
    payload = client.get("/legal/privacy").json()
    assert payload["draft"] is True
    assert payload["audience"] == "closed_friends_playtest"
    assert "en" in payload["locales"] and "cs" in payload["locales"]
    assert payload["locales"]["en"]["sections"]
    assert payload["contact"]["url"]


def test_delete_character_removes_save_and_journal(auth):
    character_id = _create_hero(auth)
    client.post(
        f"/characters/{character_id}/actions",
        headers={**auth, "Content-Type": "application/json", "Idempotency-Key": "del-test-1"},
        json={"action": "look around"},
    )

    response = client.delete(f"/characters/{character_id}", headers=auth)
    assert response.status_code == 200
    assert response.json()["deleted"] is True

    assert client.get(f"/characters/{character_id}", headers=auth).status_code == 404
    assert client.get("/characters", headers=auth).json() == []

    async def assert_rows_gone():
        async with Session() as session:
            assert await session.get(CharacterRecord, character_id) is None
            events = (
                await session.scalars(select(EventRecord).where(EventRecord.character_id == character_id))
            ).all()
            assert events == []
            analytics = (
                await session.scalars(
                    select(AnalyticsEvent).where(AnalyticsEvent.character_id == character_id)
                )
            ).all()
            assert analytics == []

    asyncio.run(assert_rows_gone())


def test_delete_character_cannot_touch_other_users_character(auth, setup_db):
    other = client.post("/auth/register", json={"username": "other_user", "password": "password123"})
    assert other.status_code == 200
    other_token = client.post(
        "/auth/login", json={"username": "other_user", "password": "password123"}
    ).json()["access_token"]
    character_id = _create_hero(auth)
    response = client.delete(
        f"/characters/{character_id}",
        headers={"Authorization": f"Bearer {other_token}"},
    )
    assert response.status_code == 404


def test_delete_all_game_data_requires_confirm(auth):
    _create_hero(auth, "A")
    _create_hero(auth, "B")
    bad = client.request(
        "DELETE",
        "/account/game-data",
        headers={**auth, "Content-Type": "application/json"},
        json={"confirm": "delete"},
    )
    assert bad.status_code == 422
    good = client.request(
        "DELETE",
        "/account/game-data",
        headers={**auth, "Content-Type": "application/json"},
        json={"confirm": "DELETE"},
    )
    assert good.status_code == 200
    assert good.json()["deleted_characters"] == 2
    assert client.get("/characters", headers=auth).json() == []