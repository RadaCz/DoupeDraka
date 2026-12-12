"""Verify ruleset authority docs stay aligned with engine constants (read-only imports).

No gameplay changes — complements ``docs/RULESET_CONTRACT_MATRIX.md`` and
``tests/test_ruleset_authority_contract.py``.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

REQUIRED_DOCS: tuple[tuple[str, tuple[str, ...]], ...] = (
    ("docs/RULESET_AUTHORITY.md", ("MAX_MVP_LEVEL", "35", "MODELED_SPELL_EFFECTS")),
    ("docs/RULESET_STEP2_OWNER_DECISIONS.md", ("Deferred mechanical forks", "A1", "35")),
    ("docs/RULESET_CONTRACT_MATRIX.md", ("35", "MAX_MVP_LEVEL", "BELL_WARDEN")),
    ("docs/GAMEPLAY_CONTRACTS_V1.md", ("35", "MAX_MVP_LEVEL")),
    ("docs/RULESET_v1.md", ("MAX_MVP_LEVEL", "BELL_WARDEN_MIN_LEVEL")),
    ("design/RULESET_v1.md", ("35", "MODELED_SPELL_EFFECTS")),
)

DOC_SPELL_COUNT_RE = re.compile(r"\b35\b")
DOC_CAP_FIVE_RE = re.compile(
    r"MAX_MVP_LEVEL.*\(?\s*5\s*\)?|cap\s+\*?\*?5\*?\*?|level\s+cap\s+\*?\*?5",
    re.IGNORECASE,
)


def engine_facts() -> dict[str, object]:
    from app.engine.ruleset_v1 import MAX_MVP_LEVEL, MVP_CLASSES, MVP_RACES
    from app.engine.spells import MODELED_SPELL_EFFECTS

    return {
        "max_mvp_level": MAX_MVP_LEVEL,
        "modeled_spell_count": len(MODELED_SPELL_EFFECTS),
        "mvp_races": sorted(MVP_RACES),
        "mvp_classes": sorted(MVP_CLASSES),
    }


def validate_docs(facts: dict[str, object]) -> list[str]:
    errors: list[str] = []
    expected_level = int(facts["max_mvp_level"])
    expected_spells = int(facts["modeled_spell_count"])

    if expected_level != 5:
        errors.append(f"validator assumes MAX_MVP_LEVEL 5 for doc patterns; engine has {expected_level}")
    if expected_spells != 35:
        errors.append(f"validator assumes 35 modeled spells; engine has {expected_spells}")

    for rel, needles in REQUIRED_DOCS:
        path = REPO / rel
        if not path.is_file():
            errors.append(f"missing required doc: {rel}")
            continue
        text = path.read_text(encoding="utf-8")
        for needle in needles:
            if needle not in text:
                errors.append(f"{rel}: missing expected token {needle!r}")
        if rel in {
            "docs/GAMEPLAY_CONTRACTS_V1.md",
            "docs/RULESET_CONTRACT_MATRIX.md",
            "design/RULESET_v1.md",
        }:
            if not DOC_SPELL_COUNT_RE.search(text):
                errors.append(f"{rel}: expected documented spell count 35")
        if rel in {
            "docs/RULESET_AUTHORITY.md",
            "docs/GAMEPLAY_CONTRACTS_V1.md",
            "docs/RULESET_CONTRACT_MATRIX.md",
        }:
            if not DOC_CAP_FIVE_RE.search(text):
                errors.append(f"{rel}: expected level cap 5 documentation")

    authority = REPO / "docs" / "RULESET_AUTHORITY.md"
    if authority.is_file():
        body = authority.read_text(encoding="utf-8")
        if "RULESET_CONTRACT_MATRIX.md" not in body:
            errors.append("RULESET_AUTHORITY.md must link RULESET_CONTRACT_MATRIX.md")
        if "validate_ruleset_doc_sync.py" not in body:
            errors.append("RULESET_AUTHORITY.md must reference validate_ruleset_doc_sync.py")

    return errors


def validate() -> list[str]:
    return validate_docs(engine_facts())


def main() -> int:
    errors = validate()
    if errors:
        for line in errors:
            print(f"ruleset-doc-sync: {line}", file=sys.stderr)
        return 1
    facts = engine_facts()
    print(
        "ruleset-doc-sync: OK "
        f"(MAX_MVP_LEVEL={facts['max_mvp_level']}, "
        f"MODELED_SPELL_EFFECTS={facts['modeled_spell_count']})"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())