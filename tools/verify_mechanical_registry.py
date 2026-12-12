"""Grep-verify mechanical registry entries exist in engine/director (UniKit-style).

Does not inventory the whole repo — complements ``chapter_one_srd_data`` and
``srd51_chapter_one_hooks.json``.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
DEFAULT_REGISTRY = REPO / "data" / "design" / "chapter_one_registry.yaml"

_SCAN_ROOTS = (
    REPO / "app",
    REPO / "localization",
    REPO / "frontend" / "src",
)


def load_registry_yaml(path: Path) -> dict[str, object]:
    schema: str | None = None
    sections: dict[str, list[str]] = {
        "quest_flags": [],
        "locations": [],
        "capability_keys": [],
    }
    section: str | None = None
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        if line == "schema: mechanical_registry_v1":
            schema = "mechanical_registry_v1"
            section = None
            continue
        if line.endswith(":") and not line.startswith("-"):
            section = line[:-1]
            sections.setdefault(section, [])
            continue
        if line.startswith("- ") and section:
            sections[section].append(line[2:].strip())
    if schema != "mechanical_registry_v1":
        raise ValueError("registry schema must be mechanical_registry_v1")
    return {"schema": schema, **sections}


def _grep_token(token: str) -> bool:
    pattern = re.compile(re.escape(token))
    for root in _SCAN_ROOTS:
        if not root.is_dir():
            continue
        for path in root.rglob("*"):
            if not path.is_file() or path.suffix not in {".py", ".ts", ".tsx", ".json", ".yaml", ".yml", ".md"}:
                continue
            try:
                text = path.read_text(encoding="utf-8", errors="ignore")
            except OSError:
                continue
            if pattern.search(text):
                return True
    return False


def validate_registry(path: Path = DEFAULT_REGISTRY) -> list[str]:
    errors: list[str] = []
    if not path.is_file():
        return [f"missing registry: {path}"]
    data = load_registry_yaml(path)
    hooks_path = REPO / "data" / "srd" / "srd51_chapter_one_hooks.json"
    hooks = json.loads(hooks_path.read_text(encoding="utf-8"))
    hook_flags: set[str] = set()
    for rows in (hooks.get("quest_flags") or {}).values():
        hook_flags.update(rows)

    for flag in data.get("quest_flags") or []:
        if flag not in hook_flags and flag not in {
            "vault_unlocked",
            "vault_first_descent_spawned",
            "vault_first_descent_story_awarded",
        }:
            errors.append(f"quest_flag {flag!r} not in srd51_chapter_one_hooks quest_flags")
        if not _grep_token(str(flag)):
            errors.append(f"quest_flag {flag!r} not found under app/localization/frontend/src")

    for location in data.get("locations") or []:
        if not _grep_token(str(location)):
            errors.append(f"location {location!r} not found in scanned product tree")

    for key in data.get("capability_keys") or []:
        if not _grep_token(str(key)):
            errors.append(f"capability_key {key!r} not found in scanned product tree")

    return errors


def main() -> int:
    errors = validate_registry()
    if errors:
        for line in errors:
            print(line, file=sys.stderr)
        return 1
    print("mechanical registry: OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())