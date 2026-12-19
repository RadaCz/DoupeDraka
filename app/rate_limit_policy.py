"""Canonical HTTP rate-limit inventory for SlowAPI + CI gate.

Incomplete slices (decorator tests without API wiring, or new routes without
limits) are forbidden. Every FastAPI app route must be either:

- listed in ``REQUIRED_RATE_LIMITED_ROUTES`` with a live ``@limiter.limit`` and
  a contract test name in ``tests/test_api_rate_limits.py``, or
- listed in ``RATE_LIMIT_ALLOWLIST`` with a narrow, intentional reason.

New endpoints: update this module + wire SlowAPI + add/extend the contract
test **in the same PR/commit**. Gate: ``tests/test_rate_limit_route_gate.py``.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

HttpMethod = Literal["GET", "POST", "PUT", "PATCH", "DELETE"]


@dataclass(frozen=True)
class RateLimitedRoute:
    method: HttpMethod
    path: str
    endpoint_name: str
    """FastAPI handler ``__name__``; SlowAPI stores ``app.api.{endpoint_name}``."""

    settings_attr: str | None
    """``Settings`` field name, or ``None`` when the limit string is hardcoded."""

    contract_test: str
    """Function name in ``tests/test_api_rate_limits.py`` that covers this route."""

    key_func_name: str | None = None
    """Expected SlowAPI key function name when non-default."""


REQUIRED_RATE_LIMITED_ROUTES: tuple[RateLimitedRoute, ...] = (
    RateLimitedRoute(
        "POST",
        "/auth/register",
        "register",
        "auth_rate_limit",
        "test_auth_register_rate_limited",
    ),
    RateLimitedRoute(
        "POST",
        "/auth/login",
        "login",
        "auth_rate_limit",
        "test_auth_register_rate_limited",
    ),
    RateLimitedRoute(
        "POST",
        "/auth/telegram",
        "telegram_login",
        "auth_rate_limit",
        "test_auth_register_rate_limited",
    ),
    RateLimitedRoute(
        "POST",
        "/auth/link-telegram",
        "link_telegram_account",
        "auth_rate_limit",
        "test_auth_register_rate_limited",
    ),
    RateLimitedRoute(
        "POST",
        "/economy/tier",
        "set_tier",
        "economy_tier_rate_limit",
        "test_economy_tier_rate_limited",
        key_func_name="session_or_client_ip_key",
    ),
    RateLimitedRoute(
        "POST",
        "/playtest/feedback",
        "submit_playtest_feedback",
        "playtest_feedback_rate_limit",
        "test_playtest_feedback_rate_limited",
    ),
    RateLimitedRoute(
        "POST",
        "/telemetry/funnel",
        "ingest_funnel_telemetry",
        None,  # hardcoded "120/minute" on the route today
        "test_telemetry_funnel_rate_limit_registered",
    ),
    RateLimitedRoute(
        "POST",
        "/characters/{character_id}/actions",
        "action",
        "action_rate_limit",
        "test_action_turns_rate_limited_per_session",
        key_func_name="session_or_client_ip_key",
    ),
    RateLimitedRoute(
        "POST",
        "/characters/{character_id}/actions/stream",
        "action_stream",
        "action_rate_limit",
        "test_action_turns_rate_limited_per_session",
        key_func_name="session_or_client_ip_key",
    ),
)


# Intentional SlowAPI exemptions. Keep narrow — prefer adding a limit over
# growing this set. Framework docs/OpenAPI + health probes are always exempt.
RATE_LIMIT_ALLOWLIST: frozenset[tuple[str, str]] = frozenset(
    {
        # Probes / framework
        ("GET", "/health"),
        ("GET", "/ready"),
        ("GET", "/openapi.json"),
        ("GET", "/docs"),
        ("GET", "/docs/oauth2-redirect"),
        ("GET", "/redoc"),
        # Public reference / legal (read-mostly; not abuse-critical yet)
        ("GET", "/reference"),
        ("GET", "/reference/spells"),
        ("GET", "/legal/privacy"),
        ("POST", "/tools/combat-calculator"),
        # Character bootstrap + sheet (settings exist for create/read limits but
        # are not wired yet — see ORPHAN_RATE_LIMIT_SETTINGS_ALLOWLIST)
        ("GET", "/characters/presets"),
        ("POST", "/characters/presets/{key}"),
        ("POST", "/characters/daily"),
        ("POST", "/characters"),
        ("GET", "/characters"),
        ("GET", "/characters/{character_id}"),
        ("GET", "/characters/{character_id}/events"),
        ("GET", "/characters/{character_id}/run-summary"),
        ("PATCH", "/characters/{character_id}/settings"),
        ("DELETE", "/characters/{character_id}"),
        ("POST", "/characters/{character_id}/revive"),
        # Economy reads / admin-gated topup
        ("GET", "/economy"),
        ("POST", "/economy/topup"),
        ("POST", "/economy/stars/invoice"),
        # Admin token-gated
        ("GET", "/admin/stats"),
        ("GET", "/admin/funnel"),
        ("GET", "/admin/funnel/view"),
        ("POST", "/admin/economy/stars/refund"),
        # Privacy wipe (authenticated; abuse surface smaller than public auth)
        ("DELETE", "/account/game-data"),
        # E2E-only seeds (gated by e2e hooks / environment)
        ("POST", "/characters/{character_id}/__e2e/bandit-ledger-evidence"),
        ("POST", "/characters/{character_id}/__e2e/cellar-goblin-combat"),
        ("POST", "/characters/{character_id}/__e2e/fallen"),
        ("POST", "/characters/{character_id}/__e2e/white-shards"),
        ("POST", "/characters/{character_id}/__e2e/green-crafted"),
        ("POST", "/characters/{character_id}/__e2e/chapter-one-natural-closure"),
        ("POST", "/characters/{character_id}/__e2e/green-hand-post-coda"),
        ("POST", "/characters/{character_id}/__e2e/echo-ward-offered"),
        ("POST", "/characters/{character_id}/__e2e/echo-charm-payoff"),
        ("POST", "/characters/{character_id}/__e2e/echo-fight-payoff"),
        ("POST", "/characters/{character_id}/__e2e/echo-silence-payoff"),
        ("POST", "/characters/{character_id}/__e2e/echo-fight-hp-floor"),
        ("POST", "/characters/{character_id}/__e2e/pin-next-skill-success"),
    }
)


# Settings fields ending in ``_rate_limit`` that are declared but not yet bound
# to a REQUIRED route. New settings must be wired or explicitly allowlisted —
# never ship a settings knob + tests without API parity.
ORPHAN_RATE_LIMIT_SETTINGS_ALLOWLIST: frozenset[str] = frozenset(
    {
        "read_rate_limit",
        "character_create_rate_limit",
    }
)


def required_route_keys() -> frozenset[tuple[str, str]]:
    return frozenset((r.method, r.path) for r in REQUIRED_RATE_LIMITED_ROUTES)


def slowapi_route_key(endpoint_name: str) -> str:
    return f"app.api.{endpoint_name}"
