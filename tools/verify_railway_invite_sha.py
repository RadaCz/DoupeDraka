#!/usr/bin/env python3
"""Compare deployed /health git_sha to the CI-green invite tip (owner gate #29).

Usage (after Railway deploy on main):
  python tools/verify_railway_invite_sha.py --base-url https://<host> --expected 7a57620...

Exit 0 when git_sha matches (full or short prefix). Exit 2 when health has no git_sha.
Does not fabricate SHA values — owner pastes expected from green CI / main tip.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import urllib.error
import urllib.request

_SHA_RE = re.compile(r"^[0-9a-fA-F]{7,40}$")


def normalize_sha(value: str) -> str:
    cleaned = value.strip().lower()
    if not _SHA_RE.fullmatch(cleaned):
        raise ValueError(f"not a git sha: {value!r}")
    return cleaned


def shas_match(actual: str, expected: str) -> bool:
    a = normalize_sha(actual)
    e = normalize_sha(expected)
    if len(e) < 40:
        return a.startswith(e)
    return a == e


def fetch_health_git_sha(base_url: str, timeout_seconds: float = 15.0) -> str | None:
    base = base_url.rstrip("/")
    for path in ("/health", "/api/health"):
        url = f"{base}{path}"
        try:
            with urllib.request.urlopen(url, timeout=timeout_seconds) as response:
                body = json.loads(response.read().decode("utf-8"))
        except (urllib.error.URLError, json.JSONDecodeError, TimeoutError):
            continue
        git_sha = body.get("git_sha")
        if git_sha:
            return str(git_sha)
    return None


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base-url", required=True, help="Railway HTTPS origin (no trailing path)")
    parser.add_argument("--expected", required=True, help="Green CI / main tip git SHA (7–40 hex)")
    parser.add_argument("--timeout", type=float, default=15.0)
    args = parser.parse_args(argv)

    try:
        expected = normalize_sha(args.expected)
    except ValueError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    actual = fetch_health_git_sha(args.base_url, timeout_seconds=args.timeout)
    if not actual:
        print(
            "ERROR: /health did not return git_sha. "
            "Confirm Railway sets RAILWAY_GIT_COMMIT_SHA or set DEPLOY_GIT_SHA on deploy.",
            file=sys.stderr,
        )
        return 2

    try:
        ok = shas_match(actual, expected)
    except ValueError as exc:
        print(f"ERROR: runtime git_sha invalid: {exc}", file=sys.stderr)
        return 1

    if not ok:
        print(f"MISMATCH: health git_sha={actual!r} expected={expected!r}", file=sys.stderr)
        return 1

    print(f"OK: health git_sha matches expected ({expected[:12]}…)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())