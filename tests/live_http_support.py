"""Loopback uvicorn for Mini App live HTTP tests (items 9 and 11)."""

from __future__ import annotations

import os
import socket
import subprocess
import sys
import time
from contextlib import contextmanager
from typing import Iterator

import httpx
import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Test-only token. Matches the unsigned-secret used by Telegram auth unit tests.
LIVE_BOT_TOKEN = "123456:TEST-TOKEN-not-a-real-secret"


def _free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("127.0.0.1", 0))
        return int(sock.getsockname()[1])


def _wait_ready(base: str, proc: subprocess.Popen[bytes], timeout_s: float = 45.0) -> None:
    deadline = time.monotonic() + timeout_s
    last_error: Exception | None = None
    with httpx.Client(base_url=base, timeout=5.0) as client:
        while time.monotonic() < deadline:
            if proc.poll() is not None:
                err = ""
                if proc.stderr is not None:
                    err = proc.stderr.read().decode("utf-8", errors="replace")[-2000:]
                raise AssertionError(f"uvicorn exited before ready at {base}: {err}")
            try:
                ready = client.get("/ready")
                if ready.status_code == 200:
                    return
            except Exception as exc:  # pragma: no cover - poll loop
                last_error = exc
            time.sleep(0.25)
    raise AssertionError(f"uvicorn never became ready at {base}: {last_error}")


@contextmanager
def live_api_server(extra_env: dict[str, str] | None = None) -> Iterator[str]:
    if os.environ.get("DOUPE_LIVE_HTTP", "").strip() != "1":
        pytest.skip("DOUPE_LIVE_HTTP=1 required for live HTTP integration")
    port = _free_port()
    base = f"http://127.0.0.1:{port}"
    env = {
        **os.environ,
        "DB_BOOTSTRAP": "none",
        "BOT_TOKEN": LIVE_BOT_TOKEN,
    }
    if extra_env:
        env.update(extra_env)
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
        _wait_ready(base, proc)
        yield base
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=15)
        except subprocess.TimeoutExpired:
            proc.kill()
