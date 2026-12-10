"""Live HTTP abuse: auth rate limit and forged Telegram initData (queue item 13).

Skipped unless DOUPE_LIVE_HTTP=1. Does not modify tests/test_telegram_auth.py.
"""

from __future__ import annotations

import json
import uuid

import httpx
import pytest

from app.auth.telegram import build_init_data
from tests.live_http_support import LIVE_BOT_TOKEN, live_api_server

pytestmark = pytest.mark.live_http


def _signed_init_data(user_id: int) -> str:
    payload = {"id": user_id, "username": f"live_tg_{user_id}", "first_name": "Live"}
    return build_init_data(
        {"user": json.dumps(payload), "query_id": "LIVE"},
        LIVE_BOT_TOKEN,
    )


def _tamper_hash(init_data: str) -> str:
    parts = []
    for part in init_data.split("&"):
        if part.startswith("hash="):
            digest = part.split("=", 1)[1]
            flipped = ("0" if digest[:1] != "0" else "1") + digest[1:]
            parts.append(f"hash={flipped}")
        else:
            parts.append(part)
    return "&".join(parts)


def test_live_forged_telegram_init_data_is_rejected():
    with live_api_server() as base:
        with httpx.Client(base_url=base, timeout=30.0) as client:
            forged = client.post("/auth/telegram", json={"init_data": "user=1&hash=deadbeef"})
            assert forged.status_code == 401, forged.text
            assert "access_token" not in forged.json()

            tampered = client.post(
                "/auth/telegram",
                json={"init_data": _tamper_hash(_signed_init_data(910_001))},
            )
            assert tampered.status_code == 401, tampered.text
            assert "access_token" not in tampered.json()

            blank = client.post("/auth/telegram", json={"init_data": " "})
            assert blank.status_code == 401, blank.text

            empty = client.post("/auth/telegram", json={"init_data": ""})
            assert empty.status_code == 422, empty.text

            valid = client.post(
                "/auth/telegram",
                json={"init_data": _signed_init_data(910_002)},
            )
            assert valid.status_code == 200, valid.text
            assert valid.json().get("access_token")


def test_live_auth_register_is_rate_limited():
    with live_api_server({"AUTH_RATE_LIMIT": "3/minute"}) as base:
        with httpx.Client(base_url=base, timeout=30.0) as client:
            for index in range(3):
                response = client.post(
                    "/auth/register",
                    json={"username": f"live_abuse_{uuid.uuid4().hex[:8]}_{index}", "password": "password123"},
                )
                assert response.status_code in (200, 201), response.text
            limited = client.post(
                "/auth/register",
                json={"username": f"live_abuse_blocked_{uuid.uuid4().hex[:8]}", "password": "password123"},
            )
            assert limited.status_code == 429, limited.text
            body = limited.json()
            assert body["error"] == "rate_limit_exceeded"
