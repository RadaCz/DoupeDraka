"""Load GH_TOKEN from repo .env then exec gh (workers do not auto-load .env)."""
from __future__ import annotations

import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ENV = ROOT / ".env"


def read_gh_token() -> str:
    if os.environ.get("GH_TOKEN"):
        return os.environ["GH_TOKEN"]
    if os.environ.get("GITHUB_TOKEN"):
        return os.environ["GITHUB_TOKEN"]
    if not ENV.exists():
        raise SystemExit(f"missing {ENV} (set GH_TOKEN in environment or add GH_TOKEN=… to .env)")
    for line in ENV.read_text(encoding="utf-8").splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        m = re.match(r"^GH_TOKEN=(.+)$", stripped)
        if m:
            v = m.group(1).strip()
            if (v.startswith('"') and v.endswith('"')) or (v.startswith("'") and v.endswith("'")):
                v = v[1:-1]
            if v.startswith("$env:"):
                v = v[5:].strip()
            return v
    raise SystemExit("GH_TOKEN= not found in .env")


def ensure_gh_token() -> None:
    if os.environ.get("GH_TOKEN"):
        return
    token = read_gh_token()
    os.environ["GH_TOKEN"] = token


def gh_launch_argv(gh_args: list[str]) -> list[str]:
    """Build argv to run `gh` with token loaded (local: use run_gh; remote CI: gh on PATH)."""
    return ["gh", *gh_args]


def run_gh(
    gh_args: list[str],
    *,
    check: bool = False,
    **kwargs,
) -> subprocess.CompletedProcess[str]:
    ensure_gh_token()
    env = kwargs.pop("env", None)
    if env is None:
        env = os.environ.copy()
    else:
        env = {**env}
    if not env.get("GH_TOKEN"):
        ensure_gh_token()
        env["GH_TOKEN"] = os.environ["GH_TOKEN"]
    proc = subprocess.run(
        gh_launch_argv(gh_args),
        env=env,
        check=check,
        **kwargs,
    )
    return proc


def main() -> int:
    return run_gh(sys.argv[1:]).returncode


if __name__ == "__main__":
    raise SystemExit(main())