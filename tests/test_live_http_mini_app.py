"""Real TCP smoke for Mini App HTTP surface (items 9 and 11).

Skipped unless DOUPE_LIVE_HTTP=1 — backend-postgres starts uvicorn on loopback.
Action streaming is SSE until event: complete. There is no WebSocket route.
"""

from __future__ import annotations

from typing import Iterator

import httpx
import pytest
from starlette.routing import WebSocketRoute

from app.api import app
from tests.live_http_support import live_api_server

pytestmark = pytest.mark.live_http


def _walk_routes(routes):
    for route in routes:
        yield route
        nested = getattr(route, "routes", None)
        if nested:
            yield from _walk_routes(nested)


def test_api_exposes_sse_not_websocket():
    sockets = [
        getattr(route, "path", "")
        for route in _walk_routes(app.routes)
        if isinstance(route, WebSocketRoute)
    ]
    assert sockets == []


@pytest.fixture(scope="module")
def live_api_base() -> Iterator[str]:
    with live_api_server() as base:
        yield base


def test_live_auth_character_and_action_over_tcp(live_api_base: str):
    import uuid

    username = f"live_http_{uuid.uuid4().hex[:8]}"
    with httpx.Client(base_url=live_api_base, timeout=60.0) as client:
        reg = client.post("/auth/register", json={"username": username, "password": "password123"})
        assert reg.status_code in (200, 201), reg.text
        login = client.post("/auth/login", json={"username": username, "password": "password123"})
        assert login.status_code == 200, login.text
        token = login.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}

        created = client.post("/characters/presets/tank", headers=headers)
        assert created.status_code == 201, created.text
        character_id = created.json()["id"]

        action = client.post(
            f"/characters/{character_id}/actions",
            json={"action": "look around"},
            headers={**headers, "Idempotency-Key": "live-http-smoke-1"},
        )
        assert action.status_code == 200, action.text
        body = action.json()
        assert "character" in body
        assert body.get("events") or body.get("narration")


def test_live_action_stream_sse_completes(live_api_base: str):
    import uuid

    username = f"live_sse_{uuid.uuid4().hex[:8]}"
    with httpx.Client(base_url=live_api_base, timeout=90.0) as client:
        reg = client.post("/auth/register", json={"username": username, "password": "password123"})
        assert reg.status_code in (200, 201), reg.text
        login = client.post("/auth/login", json={"username": username, "password": "password123"})
        assert login.status_code == 200, login.text
        token = login.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}
        created = client.post("/characters/presets/tank", headers=headers)
        assert created.status_code == 201, created.text
        character_id = created.json()["id"]

        with client.stream(
            "POST",
            f"/characters/{character_id}/actions/stream",
            json={"action": "look"},
            headers={**headers, "Idempotency-Key": "live-http-sse-1"},
        ) as response:
            assert response.status_code == 200, response.read().decode("utf-8", errors="replace")
            content_type = response.headers.get("content-type", "")
            assert content_type.startswith("text/event-stream"), content_type
            assert not response.headers.get("upgrade")
            chunks: list[str] = []
            for line in response.iter_lines():
                if line:
                    chunks.append(line)
                if "event: complete" in "\n".join(chunks):
                    break
            joined = "\n".join(chunks)
            assert "event: turn" in joined, joined
            assert "event: complete" in joined, joined
