"""Deploy-time metadata for orchestrator health (invite-gate SHA parity)."""

from __future__ import annotations

import os

_ENV_KEYS = (
    "DEPLOY_GIT_SHA",
    "RAILWAY_GIT_COMMIT_SHA",
    "GIT_COMMIT_SHA",
    "GITHUB_SHA",
    "SOURCE_VERSION",
)


def deploy_git_sha() -> str | None:
    """Git commit at deploy/runtime, when the platform injects it (never fabricated)."""
    for key in _ENV_KEYS:
        value = os.environ.get(key, "").strip()
        if value:
            return value
    return None