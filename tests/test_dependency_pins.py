"""Guardrail: known-bad dependency minors must not return via unpinned installs."""

from __future__ import annotations

import importlib.metadata

import pytest


def test_opentelemetry_api_pinned_below_1_46():
    version = importlib.metadata.version("opentelemetry-api")
    parts = tuple(int(p) for p in version.split(".")[:2])
    assert parts < (1, 46), f"opentelemetry-api {version} breaks FastAPI ASGI logging integration"


def test_fastapi_app_health_smoke():
    """ASGI stack serves a normal request (not only import)."""
    from fastapi.testclient import TestClient

    from app.api import app

    client = TestClient(app)
    assert client.get("/health").status_code == 200