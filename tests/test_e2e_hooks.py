"""E2E-only API hooks — must not exist in production configuration."""

from __future__ import annotations

import pytest

from app.api import e2e_hooks_enabled

pytestmark = pytest.mark.integration


def test_cellar_combat_route_gated_by_e2e_hooks_flag(monkeypatch):
    monkeypatch.setattr("app.api.get_settings", lambda: type("S", (), {"bot_token": "production"})())
    assert not e2e_hooks_enabled()


def test_e2e_hooks_enabled_for_playwright_token(monkeypatch):
    monkeypatch.setattr("app.api.get_settings", lambda: type("S", (), {"bot_token": "123456:e2e-test-token"})())
    assert e2e_hooks_enabled()