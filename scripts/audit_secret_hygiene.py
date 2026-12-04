#!/usr/bin/env python3
"""S-01 distribution hygiene: tracked tree, export ZIP, local artifacts, git history.

Never prints secret values — only file paths / commit SHAs where patterns match.
Ops must rotate any real keys found historically; this script only reports locations.
"""

from __future__ import annotations

import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from secret_scan import PATTERNS, SKIP_DIRS, SKIP_FILES  # noqa: E402


SENSITIVE_LOCAL = (
    ".env",
    ".aider.chat.history.md",
    ".aider.input.history",
    "data/dnd.db",
)


def _scan_text(label: str, text: str) -> list[str]:
    hits: list[str] = []
    for name, pattern in PATTERNS:
        if pattern.search(text):
            hits.append(f"{label}: suspected {name}")
    return hits


def check_tracked() -> list[str]:
    findings: list[str] = []
    out = subprocess.check_output(["git", "ls-files", "-z"], cwd=ROOT)
    for part in out.decode("utf-8", "surrogateescape").split("\0"):
        if not part:
            continue
        if part in SKIP_FILES or any(seg in part.replace("\\", "/").split("/") for seg in SKIP_DIRS):
            continue
        path = ROOT / part
        if not path.is_file():
            continue
        try:
            text = path.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        findings.extend(_scan_text(f"tracked:{part}", text))
    return findings


def check_local_artifacts() -> list[str]:
    notes: list[str] = []
    for rel in SENSITIVE_LOCAL:
        path = ROOT / rel
        if path.exists():
            notes.append(f"local-artifact-present:{rel} (must not ship in ZIP; rotate keys if real)")
    return notes


def check_git_history(max_commits: int = 40) -> list[str]:
    """Scan recent commits for sensitive *paths* and high-risk tracked blobs only."""
    findings: list[str] = []
    high_risk = {".env", ".env.local", ".env.production", "credentials.json", "secrets.yaml"}
    try:
        shas = subprocess.check_output(
            ["git", "rev-list", f"--max-count={max_commits}", "HEAD"],
            cwd=ROOT,
            text=True,
        ).splitlines()
    except subprocess.CalledProcessError:
        return ["git-history: unavailable"]
    for sha in shas:
        try:
            names = subprocess.check_output(
                ["git", "ls-tree", "-r", "--name-only", sha],
                cwd=ROOT,
                text=True,
                stderr=subprocess.DEVNULL,
            ).splitlines()
        except subprocess.CalledProcessError:
            continue
        for name in names:
            base = name.rsplit("/", 1)[-1]
            if name in SENSITIVE_LOCAL or base in high_risk or name.endswith(".env"):
                findings.append(f"git-history:{sha[:10]} tracks sensitive path {name}")
                try:
                    blob = subprocess.check_output(
                        ["git", "show", f"{sha}:{name}"],
                        cwd=ROOT,
                        stderr=subprocess.DEVNULL,
                    )
                except subprocess.CalledProcessError:
                    continue
                text = blob.decode("utf-8", errors="ignore")
                for hit in _scan_text(f"git-history:{sha[:10]}:{name}", text)[:1]:
                    findings.append(hit)
    return findings


def check_export_zip() -> list[str]:
    findings: list[str] = []
    exclude_prefixes = (
        ".git/",
        "node_modules/",
        "frontend/dist/",
        ".venv/",
        "__pycache__/",
        ".pytest_cache/",
        ".wt-baseline/",
        "data/",
    )
    exclude_names = {".env", ".aider.chat.history.md", ".aider.input.history"}
    with tempfile.TemporaryDirectory(prefix="doupe-export-") as tmp:
        files = subprocess.check_output(["git", "ls-files"], cwd=ROOT, text=True).splitlines()
        zip_path = Path(tmp) / "check.zip"
        with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as archive:
            for rel in files:
                if rel in exclude_names:
                    continue
                if any(rel.startswith(prefix) for prefix in exclude_prefixes):
                    continue
                archive.write(ROOT / rel, rel)
        with zipfile.ZipFile(zip_path) as archive:
            names = set(archive.namelist())
            for banned in exclude_names | {"data/dnd.db"}:
                if banned in names or any(n.endswith(banned) for n in names):
                    findings.append(f"export-zip: contains banned path {banned}")
            for name in names:
                if name.endswith("/") or name in SKIP_FILES:
                    continue
                data = archive.read(name)
                if b"\0" in data[:1024]:
                    continue
                text = data.decode("utf-8", errors="ignore")
                findings.extend(_scan_text(f"export-zip:{name}", text)[:1])
    return findings


def main() -> int:
    findings: list[str] = []
    findings.extend(check_tracked())
    findings.extend(check_local_artifacts())
    findings.extend(check_export_zip())
    # Git history scan is advisory for ops; fail only on tracked/export hits with secret patterns
    history = check_git_history()
    pattern_history = [h for h in history if "suspected" in h]
    path_history = [h for h in history if "tracks sensitive path" in h]

    hard = [f for f in findings if "suspected" in f]
    soft = [f for f in findings if "suspected" not in f] + path_history

    if soft:
        print("Secret hygiene notes (ops):")
        for line in sorted(set(soft)):
            print(f"  {line}")
    if pattern_history:
        print("Secret hygiene — git history pattern hits (rotate if real; values not shown):")
        for line in sorted(set(pattern_history))[:40]:
            print(f"  {line}")
        if len(set(pattern_history)) > 40:
            print(f"  … {len(set(pattern_history)) - 40} more")
    if hard:
        print("Secret hygiene FAILED (tracked/export):")
        for line in sorted(set(hard)):
            print(f"  {line}")
        return 1
    print("Secret hygiene: OK (tracked + export clean of secret patterns)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
