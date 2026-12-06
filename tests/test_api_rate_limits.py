"""API rate limits return 429 with a stable JSON error shape.

Contract coverage for routes in ``app.rate_limit_policy.REQUIRED_RATE_LIMITED_ROUTES``.
New rate-limited endpoints must extend this module in the same change as the
``@limiter.limit`` wiring (see ``tests/test_rate_limit_route_gate.py``).
"""

import asyncio

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import text

from app.api import app, limiter
from app.db import Session, init_db
from app.rate_limit_policy import slowapi_route_key

client = TestClient(app)

_FEEDBACK_BODY = {"rating": 3, "fun": "ok"}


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


def _register_and_login(username: str) -> dict[str, str]:
    password = "password123"
    assert client.post("/auth/register", json={"username": username, "password": password}).status_code == 200
    limiter.reset()
    token = client.post("/auth/login", json={"username": username, "password": password}).json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def test_auth_register_rate_limited(setup_db):
    """Auth family (register/login/telegram/link) shares ``auth_rate_limit``."""
    limiter.reset()
    for i in range(10):
        response = client.post(
            "/auth/register",
            json={"username": f"auth-rate-{i}", "password": "password123"},
        )
        assert response.status_code == 200

    limited = client.post(
        "/auth/register",
        json={"username": "auth-rate-blocked", "password": "password123"},
    )
    assert limited.status_code == 429
    body = limited.json()
    assert body["error"] == "rate_limit_exceeded"
    assert "detail" in body


def test_playtest_feedback_rate_limited(setup_db):
    limiter.reset()
    for _ in range(10):
        response = client.post("/playtest/feedback", json=_FEEDBACK_BODY)
        assert response.status_code == 200

    limited = client.post("/playtest/feedback", json=_FEEDBACK_BODY)
    assert limited.status_code == 429
    body = limited.json()
    assert body["error"] == "rate_limit_exceeded"
    assert "detail" in body


def test_action_turns_rate_limited_per_session(setup_db):
    auth = _register_and_login("rate-action-user")
    limiter.reset()
    for _ in range(30):
        response = client.post(
            "/characters/missing-id/actions",
            json={"action": "look around"},
            headers=auth,
        )
        assert response.status_code in {404, 422}

    limited = client.post(
        "/characters/missing-id/actions",
        json={"action": "look around"},
        headers=auth,
    )
    assert limited.status_code == 429
    assert limited.json()["error"] == "rate_limit_exceeded"


def test_action_rate_limit_isolated_between_sessions(setup_db):
    auth_a = _register_and_login("rate-user-a")
    auth_b = _register_and_login("rate-user-b")
    limiter.reset()
    for _ in range(30):
        assert client.post(
            "/characters/missing/actions",
            json={"action": "wait"},
            headers=auth_a,
        ).status_code in {404, 422}

    blocked = client.post(
        "/characters/missing/actions",
        json={"action": "wait"},
        headers=auth_a,
    )
    assert blocked.status_code == 429

    still_ok = client.post(
        "/characters/missing/actions",
        json={"action": "wait"},
        headers=auth_b,
    )
    assert still_ok.status_code in {404, 422}


def test_economy_tier_rate_limited(setup_db):
    auth = _register_and_login("tier-rate-user")
    limiter.reset()
    for _ in range(20):
        response = client.post("/economy/tier", json={"tier": "lite"}, headers=auth)
        assert response.status_code == 200

    limited = client.post("/economy/tier", json={"tier": "lite"}, headers=auth)
    assert limited.status_code == 429
    assert limited.json()["error"] == "rate_limit_exceeded"


def test_telemetry_funnel_rate_limit_registered():
    """Telemetry uses a high ceiling (120/min); assert SlowAPI registration parity.

    Full 429 burn-in is intentionally avoided here; inventory gate still requires
    the decorator, and abuse ceilings stay covered by the shared 429 JSON shape
    tests on cheaper routes.
    """
    key = slowapi_route_key("ingest_funnel_telemetry")
    limits = limiter._route_limits.get(key)
    assert limits, f"missing SlowAPI limit for {key}"
    assert any("120" in str(lim.limit) for lim in limits)