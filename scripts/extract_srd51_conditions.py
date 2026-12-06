"""Extract SRD 5.1 condition and damage-type entries from the CC PDF.

The PDF is gitignored (``SRD_CC_v5.1.pdf`` at the repo root) and has no
outline. pypdf text is the source. Regeneration:

    python scripts/extract_srd51_conditions.py

Heuristics (this file is the record):

- Damage types are the headed list on the combat "Damage Types" page.
  Each entry is a line ``Name. definition``. The section ends at
  "Damage Resistance". Page index 96 is tried first (printed page 97).
- Conditions are Appendix PH-A. A condition name is a line that is one
  Capitalized word of five or more letters, after the ``Conditions``
  heading and before Appendix PH-B. Page index 357 is tried first
  (printed pages 358–359). The title ``Conditions`` is not an entry.
- pypdf separates words with a tab, a carriage return, and a nbsp.
  Carriage returns are turned into spaces before lines are split, or
  every word becomes its own line. It also splits words at line breaks
  (``condit ion``, ``sigh t``). Those splits are repaired from a fixed
  list in this file. A generic join is not used: it glued real words
  such as "creature have".
"""

from __future__ import annotations

import json
import re
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
PDF_PATH = REPO / "SRD_CC_v5.1.pdf"
OUT_PATH = REPO / "data" / "srd" / "srd51_conditions_damage.json"

DAMAGE_PAGE_HINT = 96
CONDITIONS_PAGE_HINT = 357

_HEADING = re.compile(r"^[A-Z][a-z]{4,}$")
_DAMAGE_ENTRY = re.compile(r"^([A-Z][a-z]+)\.\s+(.*)$")
_SKIP_CONDITION_HEADINGS = frozenset({"Conditions", "Level", "Effect", "Appendix"})


def _norm(text: str) -> str:
    text = (
        text.replace("\u00ad", "")
        .replace("\u200b", "")
        .replace("\u00a0", " ")
        .replace("\t", " ")
        .replace("’", "'")
        .replace("`", "'")
    )
    return re.sub(r"[ ]+", " ", text).strip()


# Spaces pypdf inserted inside a word on these two sections. Applied in order.
# A generic "join any short fragment" pass also glued real words (creature + have).
_SPLIT_REPAIRS = (
    ("long-‐term", "long-term"),
    ("long-‐ term", "long-term"),
    ("thunder-‐‑wave", "thunderwave"),
    ("thunder-‐ wave", "thunderwave"),
    ("condit ion", "condition"),
    ("descripti on", "description"),
    ("sigh t", "sight"),
    ("adva ntage", "advantage"),
    ("automat ically", "automatically"),
    ("bl ast", "blast"),
    ("t he", "the"),
    ("abilities o r", "abilities or"),
    ("abilitieso r", "abilities or"),
    ("check t o", "check to"),
    ("checkt o", "check to"),
    ("exhaustion h as", "exhaustion has"),
    ("exhaustionh as", "exhaustion has"),
    ("It s ", "Its "),
    ("it s ", "its "),
    ("whatev er", "whatever"),
    ("creatur e", "creature"),
    ("obje ct", "object"),
)


def _repair_splits(text: str) -> str:
    """Join spaces that pypdf inserted inside a word. See module docstring."""
    for broken, fixed in _SPLIT_REPAIRS:
        text = text.replace(broken, fixed)
    return text


def _lines(raw: str) -> list[str]:
    # pypdf separates words with ``\\t\\r \\xa0``. ``splitlines`` would break
    # on that ``\\r`` and turn every word into its own line. Keep visual lines.
    raw = raw.replace("\r", " ")
    return [cleaned for line in raw.split("\n") if (cleaned := _norm(line))]


def _page_text(reader: object, index: int) -> str:
    pages = reader.pages  # type: ignore[attr-defined]
    return pages[index].extract_text() or ""


def _find_page(reader: object, hint: int, predicate) -> tuple[int, str]:
    count = len(reader.pages)  # type: ignore[attr-defined]
    if 0 <= hint < count:
        text = _page_text(reader, hint)
        if predicate(text):
            return hint, text
    for index in range(count):
        text = _page_text(reader, index)
        if predicate(text):
            return index, text
    raise RuntimeError("SRD section not found in the PDF")


def _open_reader(pdf_path: Path):
    from pypdf import PdfReader

    if not pdf_path.is_file():
        raise FileNotFoundError(pdf_path)
    return PdfReader(str(pdf_path))


def extract_damage_types(reader: object) -> dict[str, dict[str, object]]:
    index, first = _find_page(
        reader,
        DAMAGE_PAGE_HINT,
        lambda text: "Damage Types" in text and "Bludgeoning" in text,
    )
    raw = first
    # The list starts on this page; resistance rules follow on the same page.
    lines = _lines(raw)
    started = False
    current: str | None = None
    buf: list[str] = []
    found: dict[str, dict[str, object]] = {}

    def flush() -> None:
        nonlocal current, buf
        if not current:
            return
        definition = _repair_splits(" ".join(buf).strip())
        found[current.casefold()] = {
            "name": current,
            "definition": definition,
            "pdf_page": index + 1,
        }
        current = None
        buf = []

    for line in lines:
        if not started:
            if line == "Damage Types" or line.startswith("Damage Types"):
                started = True
            continue
        if line.startswith("Damage Resistance"):
            break
        match = _DAMAGE_ENTRY.match(line)
        if match:
            flush()
            current = match.group(1)
            buf = [match.group(2)]
            continue
        if current:
            buf.append(line)
    flush()
    if len(found) < 10:
        raise RuntimeError(f"Damage-type extract looks truncated: {sorted(found)}")
    return dict(sorted(found.items()))


def extract_conditions(reader: object) -> dict[str, dict[str, object]]:
    index, first = _find_page(
        reader,
        CONDITIONS_PAGE_HINT,
        lambda text: "Appendix PH-A" in text and "Blinded" in text,
    )
    chunks = [first]
    count = len(reader.pages)  # type: ignore[attr-defined]
    if index + 1 < count:
        chunks.append(_page_text(reader, index + 1))
    lines: list[str] = []
    for chunk in chunks:
        lines.extend(_lines(chunk))

    in_appendix = False
    collecting = False
    current: str | None = None
    buf: list[str] = []
    found: dict[str, dict[str, object]] = {}

    def flush() -> None:
        nonlocal current, buf
        if not current:
            return
        definition = _repair_splits(" ".join(part.lstrip("•").strip() for part in buf).strip())
        found[current.casefold()] = {
            "name": current,
            "definition": definition,
            "pdf_page": index + 1,
        }
        current = None
        buf = []

    for line in lines:
        if "Appendix PH-A" in line:
            in_appendix = True
            continue
        if not in_appendix:
            continue
        if line.startswith("Appendix PH-B") or line.startswith("Fantasy-Historical"):
            break
        if "Document 5.1" in line or line.startswith("System Reference"):
            continue
        if not collecting:
            if line == "Conditions":
                collecting = True
            continue
        if _HEADING.fullmatch(line) and line not in _SKIP_CONDITION_HEADINGS:
            flush()
            current = line
            buf = []
            continue
        if current:
            buf.append(line)
    flush()
    if len(found) < 10:
        raise RuntimeError(f"Condition extract looks truncated: {sorted(found)}")
    return dict(sorted(found.items()))


def build_artifact(pdf_path: Path | None = None) -> dict[str, object]:
    path = pdf_path or PDF_PATH
    reader = _open_reader(path)
    conditions = extract_conditions(reader)
    damage_types = extract_damage_types(reader)
    return {
        "source_pdf": "SRD_CC_v5.1.pdf",
        "source_note": (
            "Creative Commons SRD 5.1 at the repo root. Gitignored "
            "(.gitignore: SRD_CC_v5.1.pdf); CI checks the JSON, not the PDF."
        ),
        "extractor": "scripts/extract_srd51_conditions.py",
        "heuristics": [
            "pypdf text only; this PDF has no outline",
            "Damage types: headed list 'Damage Types', entries 'Name. definition', stop before 'Damage Resistance' (printed page 97)",
            "Conditions: Appendix PH-A, one Capitalized word per heading, stop before Appendix PH-B (printed pages 358-359)",
            "Intra-word spaces from line breaks are repaired from a fixed list in the extractor (no generic join)",
        ],
        "conditions": conditions,
        "damage_types": damage_types,
    }


def main() -> None:
    artifact = build_artifact()
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(json.dumps(artifact, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    conditions = artifact["conditions"]
    damage_types = artifact["damage_types"]
    assert isinstance(conditions, dict) and isinstance(damage_types, dict)
    print(f"wrote {OUT_PATH}")
    print(f"conditions ({len(conditions)}): {', '.join(conditions)}")
    print(f"damage_types ({len(damage_types)}): {', '.join(damage_types)}")


if __name__ == "__main__":
    main()
