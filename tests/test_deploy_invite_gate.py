"""Machine prep for master queue item 29 — deploy SHA + invite doc contracts."""

from __future__ import annotations

from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.api import app
from tools import verify_railway_invite_sha as invite_sha_tool

REPO = Path(__file__).resolve().parents[1]
CLOSED_ALPHA = REPO / "docs" / "CLOSED_ALPHA_PLAYTEST_NOTES.md"
FRIENDS_GUIDE = REPO / "docs" / "FRIENDS_PLAYTEST_GUIDE.md"

client = TestClient(app)


@pytest.fixture
def setup_db():
    import asyncio

    from app.db import Session, init_db
    from sqlalchemy import text

    asyncio.run(init_db())
    yield

    async def cleanup():
        async with Session() as session:
            await session.execute(text("DELETE FROM energy_transactions"))
            await session.execute(text("DELETE FROM api_keys"))
            await session.execute(text("DELETE FROM characters"))
            await session.execute(text("DELETE FROM events"))
            await session.execute(text("DELETE FROM users"))
            await session.commit()

    asyncio.run(cleanup())


@pytest.mark.parametrize(
    "env_key,env_value",
    [
        ("RAILWAY_GIT_COMMIT_SHA", "424e8368648fddc0d98d1efdab39c1d47304774e"),
        ("DEPLOY_GIT_SHA", "deadbeef"),
    ],
)
def test_deploy_git_sha_reads_platform_env(monkeypatch, env_key, env_value):
    monkeypatch.delenv("DEPLOY_GIT_SHA", raising=False)
    monkeypatch.delenv("RAILWAY_GIT_COMMIT_SHA", raising=False)
    monkeypatch.delenv("GIT_COMMIT_SHA", raising=False)
    monkeypatch.setenv(env_key, env_value)
    from app.deploy_metadata import deploy_git_sha

    assert deploy_git_sha() == env_value


def test_health_includes_git_sha_null_when_unset(setup_db, monkeypatch):
    from app.deploy_metadata import _ENV_KEYS

    for key in _ENV_KEYS:
        monkeypatch.delenv(key, raising=False)
    response = client.get("/health")
    assert response.status_code == 200
    body = response.json()
    assert "git_sha" in body
    assert body["git_sha"] is None


def test_health_includes_git_sha_when_env_set(setup_db, monkeypatch):
    sha = "424e8368648fddc0d98d1efdab39c1d47304774e"
    monkeypatch.setenv("RAILWAY_GIT_COMMIT_SHA", sha)
    response = client.get("/health")
    body = response.json()
    assert body["git_sha"] == sha


def test_shas_match_short_prefix():
    full = "424e8368648fddc0d98d1efdab39c1d47304774e"
    assert invite_sha_tool.shas_match(full, "424e8368")
    assert not invite_sha_tool.shas_match(full, "00000000")


def test_closed_alpha_playtest_notes_has_invite_gate_skeleton():
    text = CLOSED_ALPHA.read_text(encoding="utf-8")
    for heading in (
        "## Merge / CI honesty",
        "## Manual Telegram WebView smoke — Android + iOS",
        "## Invite checklist",
        "### Exact owner asks",
    ):
        assert heading in text, heading
    for step in range(1, 12):
        assert f"| W{step} |" in text, f"missing W{step} row"
    assert "Railway runtime SHA" in text
    assert "Railway runtime SHA is NOT VERIFIED" in text
    assert "`________`" in text


def test_friends_playtest_guide_facilitator_gate_placeholders():
    text = FRIENDS_GUIDE.read_text(encoding="utf-8")
    for heading in (
        "## Facilitator gates (owner — before invites)",
        "## Ready to invite friends?",
    ):
        assert heading in text, heading
    assert "Railway **runtime SHA** recorded" in text
    assert "**NOT VERIFIED**" in text
    assert "`________`" in text
    assert "W1–W11" in text
    assert "verify_railway_invite_sha.py" in text
    assert "tools/verify_railway_invite_sha.py" in text