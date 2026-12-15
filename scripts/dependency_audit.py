"""Dependency audit for the hash-locked backend install (queue item 13).

Runs pip-audit against the production and development lock files used by CI/Docker.
Findings whose id or alias is listed in scripts/dependency_audit_allowlist.txt
are ignored. Any other finding exits 1.
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ALLOWLIST_PATH = ROOT / "scripts" / "dependency_audit_allowlist.txt"
REQUIREMENTS = (
    ROOT / "requirements.lock",
    ROOT / "requirements-dev.lock",
)


def load_allowlist(path: Path = ALLOWLIST_PATH) -> set[str]:
    allowed: set[str] = set()
    if not path.is_file():
        return allowed
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.split("#", 1)[0].strip()
        if line:
            allowed.add(line)
    return allowed


def _split_allowlist(allowlist: set[str]) -> tuple[set[str], set[str]]:
    packages = {item.removeprefix("package:") for item in allowlist if item.startswith("package:")}
    identifiers = {item for item in allowlist if not item.startswith("package:")}
    return packages, identifiers


def unallowlisted(report: list[dict], allowlist: set[str]) -> list[str]:
    """Return human-readable findings that are not on the allowlist."""
    packages, identifiers = _split_allowlist(allowlist)
    leftovers: list[str] = []
    seen: set[str] = set()
    for dependency in report:
        name = str(dependency.get("name", "?"))
        if name in packages:
            continue
        version = dependency.get("version", "?")
        for vuln in dependency.get("vulns") or []:
            vuln_ids = {str(vuln.get("id") or "")}
            vuln_ids.update(str(alias) for alias in (vuln.get("aliases") or []))
            vuln_ids.discard("")
            if vuln_ids & identifiers:
                continue
            shown = vuln.get("id") or next(iter(vuln_ids), "unknown")
            line = f"{name}=={version} {shown}"
            if line not in seen:
                seen.add(line)
                leftovers.append(line)
    return leftovers


def _audit_json() -> list[dict]:
    command = [
        sys.executable,
        "-m",
        "pip_audit",
        "--format",
        "json",
        "--progress-spinner",
        "off",
        "--vulnerability-service",
        "osv",
    ]
    for requirement in REQUIREMENTS:
        command.extend(["-r", str(requirement)])
    completed = subprocess.run(command, cwd=ROOT, capture_output=True, text=True, check=False)
    stdout = (completed.stdout or "").strip()
    if not stdout:
        sys.stderr.write(completed.stderr or "pip-audit produced no JSON\n")
        raise SystemExit(completed.returncode or 1)
    try:
        parsed = json.loads(stdout)
    except json.JSONDecodeError:
        sys.stderr.write(stdout + "\n" + (completed.stderr or ""))
        raise SystemExit(1) from None
    if isinstance(parsed, dict):
        dependencies = parsed.get("dependencies")
        if not isinstance(dependencies, list):
            sys.stderr.write(stdout + "\n")
            raise SystemExit(1)
        return dependencies
    if not isinstance(parsed, list):
        sys.stderr.write(stdout + "\n")
        raise SystemExit(1)
    return parsed


def main() -> int:
    allowlist = load_allowlist()
    report = _audit_json()
    leftovers = unallowlisted(report, allowlist)
    if leftovers:
        sys.stderr.write("dependency audit findings not on the allowlist:\n")
        for line in leftovers:
            sys.stderr.write(f"  {line}\n")
        return 1
    print(f"dependency audit clean ({len(allowlist)} allowlisted ids)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
