"""Playtest feedback API stores first-party analytics rows."""

import asyncio

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select, text

from app.api import app
from app.db import AnalyticsEvent, Session, init_db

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


def test_playtest_feedback_public_accepts_notes(setup_db):
    response = client.post(
        "/playtest/feedback",
        json={"rating": 4, "fun": "Combat felt clear.", "locale": "en"},
    )
    assert response.status_code == 200
    payload = response.json()
    assert payload["accepted"] is True
    assert "issues" in payload["issue_url"] or "github" in payload["issue_url"]

    async def assert_row():
        async with Session() as session:
            rows = (
                await session.scalars(
                    select(AnalyticsEvent).where(AnalyticsEvent.event_type == "playtest_feedback")
                )
            ).all()
            assert len(rows) == 1
            assert rows[0].metadata_json["rating"] == 4

    asyncio.run(assert_row())


def test_playtest_feedback_requires_content(setup_db):
    response = client.post("/playtest/feedback", json={})
    assert response.status_code == 422