"""Extract SRD 5.1 class Hit Dice and the short-rest rule from the CC PDF.

The PDF is gitignored (``SRD_CC_v5.1.pdf`` at the repo root). Regeneration:

    python scripts/extract_srd51_class_hit_dice.py

Heuristics (this file is the record):

- Each class block contains ``Hit Dice: 1dN per {class} level`` followed by
  ``Hit Points at 1st Level``. The first such block for a class name wins.
- The short-rest rule is the paragraph that starts ``A short rest is a
  period`` and ends at ``as explained below.`` Page index 86 is tried first.
- Apostrophes are normalized. No other wording is rewritten.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
PDF_PATH = REPO / "SRD_CC_v5.1.pdf"
OUT_PATH = REPO / "data" / "srd" / "srd51_class_hit_dice.json"

SHORT_REST_PAGE_HINT = 86

_HIT_DICE = re.compile(
    r"Hit Dice:\s*1d(\d+)\s+per\s+([a-z]+)\s+level\s+Hit Points at 1st Level:\s*(\d+)",
    re.IGNORECASE,
)
_SHORT_REST = re.compile(
    r"A short rest is a period of downtime.+?as explained below\.",
    re.IGNORECASE,
)


def _norm(text: str) -> str:
    text = (
        text.replace("\u00ad", "")
        .replace("\u200b", "")
        .replace("\u00a0", " ")
        .replace("\t", " ")
        .replace("\r", " ")
        .replace("’", "'")
        .replace("`", "'")
    )
    return re.sub(r"\s+", " ", text).strip()


def _open_reader(pdf_path: Path):
    from pypdf import PdfReader

    if not pdf_path.is_file():
        raise FileNotFoundError(pdf_path)
    return PdfReader(str(pdf_path))


def build_artifact(pdf_path: Path) -> dict:
    reader = _open_reader(pdf_path)
    classes: dict[str, dict] = {}
    for index, page in enumerate(reader.pages):
        flat = _norm(page.extract_text() or "")
        for match in _HIT_DICE.finditer(flat):
            sides = int(match.group(1))
            name = match.group(2).casefold()
            level_one = int(match.group(3))
            if name in classes:
                continue
            classes[name] = {
                "name": name.title(),
                "sides": sides,
                "notation": f"1d{sides}",
                "level_one_hit_points": level_one,
                "quote": match.group(0),
                "pdf_page_index": index,
            }
    if len(classes) < 12:
        raise RuntimeError(f"expected the twelve SRD classes, found {sorted(classes)}")

    return {
        "source_pdf": "SRD_CC_v5.1.pdf",
        "source_note": (
            "Creative Commons SRD 5.1 at the repo root. Gitignored "
            "(.gitignore: SRD_CC_v5.1.pdf); CI checks the JSON, not the PDF."
        ),
        "extractor": "scripts/extract_srd51_class_hit_dice.py",
        "classes": dict(sorted(classes.items())),
        "short_rest": _short_rest(reader),
    }


def _short_rest(reader: object) -> dict:
    pages = reader.pages  # type: ignore[attr-defined]
    count = len(pages)
    order = [SHORT_REST_PAGE_HINT] + [i for i in range(count) if i != SHORT_REST_PAGE_HINT]
    for index in order:
        if not 0 <= index < count:
            continue
        flat = _norm(pages[index].extract_text() or "")
        match = _SHORT_REST.search(flat)
        if not match:
            continue
        quote = match.group(0)
        if "equal to the character's level" not in quote:
            raise RuntimeError("short-rest quote has no Hit Dice maximum")
        if "spend an additional Hit Die after each roll" not in quote:
            raise RuntimeError("short-rest quote does not allow another Hit Die")
        return {
            "quote": quote,
            "pdf_page_index": index,
            "maximum": "level",
            "additional_die_after_each_roll": True,
        }
    raise RuntimeError("SRD short rest paragraph not found in the PDF")


def main() -> None:
    artifact = build_artifact(PDF_PATH)
    OUT_PATH.write_text(json.dumps(artifact, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"wrote {OUT_PATH} ({len(artifact['classes'])} classes)")


if __name__ == "__main__":
    main()
