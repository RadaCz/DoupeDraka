"""Onboarding funnel telemetry — client batch + server milestones."""

from __future__ import annotations

import asyncio
import uuid

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select, text

from app.api import E2E_TEST_BOT_TOKEN, app
from app.db import AnalyticsEvent, Session, init_db
from app.engine.models import TurnResult
from app.funnel_telemetry import (
    FUNNEL_STAGE_ORDER,
    append_funnel_milestones_from_turn,
    persist_client_funnel_events,
)
from app.settings import get_settings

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


def _auth_headers() -> dict[str, str]:
    user = f"funnel-{uuid.uuid4().hex[:8]}"
    client.post("/auth/register", json={"username": user, "password": "password123"})
    token = client.post("/auth/login", json={"username": user, "password": "password123"}).json()[
        "access_token"
    ]
    return {"Authorization": f"Bearer {token}"}


@pytest.mark.anyio
async def test_funnel_milestones_from_turn_unit(isolated_database):
    from sqlalchemy import func

    async with Session() as session:
        char_id = "char-funnel-unit"
        result = TurnResult(
            "drink healing potion",
            ["You drink a healing potion and recover 5 HP. Your HP: 8/10."],
            True,
        )
        await append_funnel_milestones_from_turn(
            session,
            char_id,
            result,
            was_in_combat=False,
            now_in_combat=False,
            character_hp=8,
            location="The Whispering Cellar",
        )
        await session.commit()
        types = {
            row.event_type
            for row in (
                await session.scalars(
                    select(AnalyticsEvent).where(AnalyticsEvent.character_id == char_id)
                )
            ).all()
        }
        assert "first_exploration_action" in types
        assert "first_item_used" in types
        await append_funnel_milestones_from_turn(
            session,
            char_id,
            result,
            was_in_combat=False,
            now_in_combat=False,
            character_hp=8,
            location="The Whispering Cellar",
        )
        await session.commit()
        count = await session.scalar(
            select(func.count())
            .select_from(AnalyticsEvent)
            .where(
                AnalyticsEvent.character_id == char_id,
                AnalyticsEvent.event_type == "first_item_used",
            )
        )
        assert count == 1


def test_session_funnel_event_sequence(setup_db, monkeypatch):
    monkeypatch.setenv("E2E_HOOKS_ENABLED", "true")
    monkeypatch.setenv("BOT_TOKEN", E2E_TEST_BOT_TOKEN)
    monkeypatch.setenv("APP_ENVIRONMENT", "test")
    get_settings.cache_clear()

    headers = _auth_headers()
    session_id = f"sess-{uuid.uuid4().hex}"
    batch = client.post(
        "/telemetry/funnel",
        headers=headers,
        json={
            "events": [
                {
                    "event_type": "app_open",
                    "session_id": session_id,
                    "client_ts": "2026-12-06T12:00:00Z",
                },
                {
                    "event_type": "character_creation_started",
                    "session_id": session_id,
                    "client_ts": "2026-12-06T12:00:05Z",
                },
            ]
        },
    )
    assert batch.status_code == 200
    assert batch.json()["accepted"] == 2

    created = client.post(
        "/characters/presets/healer",
        headers=headers,
    ).json()
    char_id = created["id"]

    explore = client.post(
        f"/characters/{char_id}/actions",
        headers=headers,
        json={"action": "look around"},
    )
    assert explore.status_code == 200

    combat = client.post(f"/characters/{char_id}/__e2e/cellar-goblin-combat", headers=headers)
    assert combat.status_code == 200

    spell = client.post(
        f"/characters/{char_id}/actions",
        headers=headers,
        json={"action": "cast sacred flame"},
    )
    assert spell.status_code == 200

    end_turn = client.post(
        f"/characters/{char_id}/actions",
        headers=headers,
        json={"action": "end turn"},
    )
    assert end_turn.status_code == 200

    async def stock_potion():
        from dataclasses import asdict

        from sqlalchemy import update

        from app.db import CharacterRecord, decode_character_state, encode_character_state, utc_now
        from app.engine.equipment import load_character_state

        async with Session() as session:
            record = await session.get(CharacterRecord, char_id)
            character = load_character_state(decode_character_state(record.payload))
            if "healing potion" not in [i.casefold() for i in character.inventory]:
                character.inventory.append("healing potion")
            if character.hp >= character.max_hp:
                character.hp = max(1, character.max_hp - 4)
            await session.execute(
                update(CharacterRecord)
                .where(CharacterRecord.id == char_id)
                .values(
                    payload=encode_character_state(asdict(character)),
                    version=record.version + 1,
                    updated_at=utc_now(),
                )
            )
            await session.commit()

    asyncio.run(stock_potion())
    potion = client.post(
        f"/characters/{char_id}/actions",
        headers=headers,
        json={"action": "use potion"},
    )
    assert potion.status_code == 200

    fallen = client.post(f"/characters/{char_id}/__e2e/fallen", headers=headers)
    assert fallen.status_code == 200

    end = client.post(
        "/telemetry/funnel",
        headers=headers,
        json={
            "events": [
                {
                    "event_type": "session_end",
                    "session_id": session_id,
                    "character_id": char_id,
                    "client_ts": "2026-12-06T12:30:00Z",
                },
            ]
        },
    )
    assert end.status_code == 200

    async def load_types():
        async with Session() as session:
            rows = (
                await session.scalars(select(AnalyticsEvent).order_by(AnalyticsEvent.id.asc()))
            ).all()
            return [
                row.event_type
                for row in rows
                if row.character_id == char_id
                or (row.metadata_json or {}).get("session_id") == session_id
            ]

    observed = asyncio.run(load_types())
    for milestone in (
        "app_open",
        "character_creation_started",
        "character_creation_completed",
        "first_exploration_action",
        "first_combat_entered",
        "first_spell_cast",
        "first_item_used",
        "first_death_or_failure",
        "session_end",
    ):
        assert milestone in observed, f"missing {milestone} in {observed}"

    ordering = [stage for stage in FUNNEL_STAGE_ORDER if stage in observed]
    assert ordering == [stage for stage in FUNNEL_STAGE_ORDER if stage in set(observed)]

    token = "funnel-admin-token"
    monkeypatch.setenv("ADMIN_API_KEY", token)
    get_settings.cache_clear()
    funnel = client.get("/admin/funnel", headers={"X-Admin-Token": token})
    assert funnel.status_code == 200
    body = funnel.json()
    assert body["biggest_drop_off_count"] >= 0
    assert len(body["stages"]) == len(FUNNEL_STAGE_ORDER)
    view = client.get("/admin/funnel/view", headers={"X-Admin-Token": token})
    assert view.status_code == 200
    assert "Onboarding funnel" in view.text

    get_settings.cache_clear()


@pytest.mark.anyio
async def test_persist_client_funnel_events_filters_unknown(isolated_database):
    async with Session() as session:
        accepted = await persist_client_funnel_events(
            session,
            [
                {"event_type": "app_open", "session_id": "abc"},
                {"event_type": "not_allowed", "session_id": "abc"},
            ],
            user_id=1,
            username="tester",
        )
        assert accepted == 1
