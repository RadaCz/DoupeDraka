"""CI gate: FastAPI routes vs SlowAPI registry vs contract tests.

Fails when a required route loses its ``@limiter.limit``, when a new app route
is neither required nor allowlisted, or when a required route's contract test
name is missing from ``tests/test_api_rate_limits.py``.
"""

from __future__ import annotations

import inspect

import pytest
from starlette.routing import Route

from app import rate_limit_policy as policy
from app.api import app, limiter
from app.settings import Settings, get_settings
import tests.test_api_rate_limits as rate_limit_contracts

pytestmark = pytest.mark.regress

_SKIP_METHODS = frozenset({"HEAD", "OPTIONS"})


def _app_http_routes() -> list[tuple[str, str, str]]:
    """Return (METHOD, path, endpoint_name) for application HTTP routes."""
    out: list[tuple[str, str, str]] = []
    for route in app.routes:
        if not isinstance(route, Route):
            continue
        path = route.path
        endpoint = route.endpoint
        methods = route.methods or set()
        name = getattr(endpoint, "__name__", "")
        for method in sorted(methods):
            if method in _SKIP_METHODS:
                continue
            out.append((method, path, name))
    return out


def test_every_app_route_is_classified_in_rate_limit_policy():
    required = policy.required_route_keys()
    allow = policy.RATE_LIMIT_ALLOWLIST
    unclassified: list[str] = []
    for method, path, _name in _app_http_routes():
        key = (method, path)
        if key not in required and key not in allow:
            unclassified.append(f"{method} {path}")
    assert not unclassified, (
        "Unclassified HTTP routes — add @limiter.limit + REQUIRED_RATE_LIMITED_ROUTES "
        "(+ contract test), or a narrow RATE_LIMIT_ALLOWLIST entry:\n  - "
        + "\n  - ".join(unclassified)
    )


def test_required_routes_exist_on_fastapi_app():
    inventory = {(m, p) for m, p, _ in _app_http_routes()}
    missing = [
        f"{r.method} {r.path}"
        for r in policy.REQUIRED_RATE_LIMITED_ROUTES
        if (r.method, r.path) not in inventory
    ]
    assert not missing, "REQUIRED_RATE_LIMITED_ROUTES entries missing from app:\n  - " + "\n  - ".join(
        missing
    )


def test_required_routes_have_slowapi_limit_entries():
    registered = limiter._route_limits
    failures: list[str] = []
    for route in policy.REQUIRED_RATE_LIMITED_ROUTES:
        key = policy.slowapi_route_key(route.endpoint_name)
        limits = registered.get(key)
        if not limits:
            failures.append(f"{route.method} {route.path} → missing SlowAPI entry {key}")
            continue
        if route.key_func_name:
            names = {getattr(lim.key_func, "__name__", "") for lim in limits}
            if route.key_func_name not in names:
                failures.append(
                    f"{route.method} {route.path} → expected key_func "
                    f"{route.key_func_name!r}, got {sorted(names)}"
                )
    assert not failures, "Rate-limit registry / API parity broken:\n  - " + "\n  - ".join(failures)


def test_required_routes_name_existing_contract_tests():
    missing: list[str] = []
    for route in policy.REQUIRED_RATE_LIMITED_ROUTES:
        fn = getattr(rate_limit_contracts, route.contract_test, None)
        if fn is None or not callable(fn):
            missing.append(
                f"{route.method} {route.path} → missing contract test "
                f"tests/test_api_rate_limits.py::{route.contract_test}"
            )
            continue
        if not inspect.isfunction(fn):
            missing.append(f"{route.contract_test} is not a function")
    assert not missing, "Incomplete rate-limit slice (API without contract test):\n  - " + "\n  - ".join(
        missing
    )


def test_rate_limit_settings_are_wired_or_explicitly_orphaned():
    """Prevent new Settings ``*_rate_limit`` knobs from landing without route use."""
    wired = {r.settings_attr for r in policy.REQUIRED_RATE_LIMITED_ROUTES if r.settings_attr}
    declared = [
        name
        for name in Settings.model_fields
        if name.endswith("_rate_limit")
    ]
    orphans: list[str] = []
    for name in declared:
        if name in wired:
            continue
        if name in policy.ORPHAN_RATE_LIMIT_SETTINGS_ALLOWLIST:
            continue
        orphans.append(name)
    assert not orphans, (
        "Settings rate-limit fields with no REQUIRED route (wire or allowlist):\n  - "
        + "\n  - ".join(orphans)
    )
    # Sanity: allowlisted orphans still exist on Settings
    settings = get_settings()
    for name in policy.ORPHAN_RATE_LIMIT_SETTINGS_ALLOWLIST:
        assert hasattr(settings, name), f"orphan allowlist references missing setting {name}"


def test_gate_detects_missing_slowapi_entry():
    """Unit-level proof: dropping a registry entry is visible to the gate logic."""
    key = policy.slowapi_route_key("submit_playtest_feedback")
    assert key in limiter._route_limits
    removed = limiter._route_limits.pop(key)
    try:
        missing = [
            f"{r.method} {r.path}"
            for r in policy.REQUIRED_RATE_LIMITED_ROUTES
            if not limiter._route_limits.get(policy.slowapi_route_key(r.endpoint_name))
        ]
        assert "POST /playtest/feedback" in missing
    finally:
        limiter._route_limits[key] = removed
