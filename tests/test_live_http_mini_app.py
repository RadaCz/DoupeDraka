"""Real TCP smoke for Mini App HTTP surface (item 9).

Skipped unless DOUPE_LIVE_HTTP=1 — backend-postgres starts uvicorn on loopback.
"""

from __future__ import annotations

import os
import socket
import subprocess
import sys
import time
import uuid
from typing import Iterator

import httpx
import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

pytestmark = pytest.mark.live_http


def _free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("127.0.0.1", 0))
        return int(sock.getsockname()[1])


def _wait_ready(base: str, timeout_s: float = 45.0) -> None:
    deadline = time.monotonic() + timeout_s
    last_error: Exception | None = None
    with httpx.Client(base_url=base, timeout=5.0) as client:
        while time.monotonic() < deadline:
            try:
                ready = client.get("/ready")
                if ready.status_code == 200:
                    return
            except Exception as exc:  # pragma: no cover - poll loop
                last_error = exc
            time.sleep(0.25)
    raise AssertionError(f"uvicorn never became ready at {base}: {last_error}")


@pytest.fixture(scope="module")
def live_api_base() -> Iterator[str]:
    if os.environ.get("DOUPE_LIVE_HTTP", "").strip() != "1":
        pytest.skip("DOUPE_LIVE_HTTP=1 required for live HTTP integration")
    port = _free_port()
    base = f"http://127.0.0.1:{port}"
    env = {
        **os.environ,
        "DB_BOOTSTRAP": "none",
    }
    proc = subprocess.Popen(
        [
            sys.executable,
            "-m",
            "uvicorn",
            "app.api:app",
            "--host",
            "127.0.0.1",
            "--port",
            str(port),
        ],
        cwd=ROOT,
        env=env,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.PIPE,
    )
    try:
        _wait_ready(base)
        yield base
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=15)
        except subprocess.TimeoutExpired:
            proc.kill()


def test_live_auth_character_and_action_over_tcp(live_api_base: str):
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
    username = f"live_sse_{uuid.uuid4().hex[:8]}"
    with httpx.Client(base_url=live_api_base, timeout=90.0) as client:
        client.post("/auth/register", json={"username": username, "password": "password123"})
        login = client.post("/auth/login", json={"username": username, "password": "password123"})
        token = login.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}
        character_id = client.post("/characters/presets/tank", headers=headers).json()["id"]

        with client.stream(
            "POST",
            f"/characters/{character_id}/actions/stream",
            json={"action": "look"},
            headers={**headers, "Idempotency-Key": "live-http-sse-1"},
        ) as response:
            assert response.status_code == 200, response.text
            chunks = []
            for line in response.iter_lines():
                if line:
                    chunks.append(line)
                joined = "\n".join(chunks)
                if "event: complete" in joined or "event: done" in joined:
                    break
            assert chunks, "expected SSE payload from action stream"