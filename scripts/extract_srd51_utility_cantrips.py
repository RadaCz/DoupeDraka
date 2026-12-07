"""Extract four SRD 5.1 utility cantrips: Guidance, Light, Mage Hand, Spare the Dying.

The PDF is gitignored (``SRD_CC_v5.1.pdf``). Regeneration:

    python scripts/extract_srd51_utility_cantrips.py

Each entry is the cantrip heading through the sentence before the next spell
on that page. pypdf splits ``lasts`` and ``creature`` on two of the pages;
those two splits are repaired. A generic join is not used.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
PDF_PATH = REPO / "SRD_CC_v5.1.pdf"
OUT_PATH = REPO / "data" / "srd" / "srd51_utility_cantrips.json"

# name, page hint, text that begins the following spell on that page
_SPELLS = (
    ("Guidance", 150, "Guiding Bolt"),
    ("Light", 158, "Lightning Bolt"),
    ("Mage Hand", 159, "Magic Circle"),
    ("Spare the Dying", 180, "Speak with Animals"),
)

_HEADER = re.compile(
    r"^(?P<name>.+?) (?P<school>[A-Z][a-z]+) cantrip "
    r"Casting Time: (?P<casting_time>.+?) Range: (?P<range>.+?) "
    r"Components: (?P<components>.+?) Duration: (?P<duration>.+?) "
    r"(?P<body>(?:You|A) .+)$"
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
        .replace("last s ", "lasts ")
        .replace("cr eature", "creature")
    )
    text = re.sub(r"20-\W*foot", "20-foot", text)
    return re.sub(r"\s+", " ", text).strip()


def _open_reader(pdf_path: Path):
    from pypdf import PdfReader

    if not pdf_path.is_file():
        raise FileNotFoundError(pdf_path)
    return PdfReader(str(pdf_path))


def build_artifact(pdf_path: Path) -> dict:
    reader = _open_reader(pdf_path)
    pages = reader.pages
    cantrips: dict[str, dict] = {}
    for name, hint, end_marker in _SPELLS:
        index, quote = _find(pages, name, hint, end_marker)
        header = _HEADER.match(quote)
        if not header or header.group("name") != name:
            raise RuntimeError(f"could not parse {name}: {quote[:120]}")
        key = name.casefold().replace(" ", "_")
        cantrips[key] = {
            "name": name,
            "level": 0,
            "school": header.group("school").casefold(),
            "casting_time": header.group("casting_time"),
            "range": header.group("range"),
            "components": header.group("components"),
            "duration": header.group("duration"),
            "body": header.group("body"),
            "quote": quote,
            "pdf_page_index": index,
        }
    return {
        "source_pdf": "SRD_CC_v5.1.pdf",
        "source_note": (
            "Creative Commons SRD 5.1 at the repo root. Gitignored "
            "(.gitignore: SRD_CC_v5.1.pdf); CI checks the JSON, not the PDF."
        ),
        "extractor": "scripts/extract_srd51_utility_cantrips.py",
        "cantrips": cantrips,
    }


def _find(pages: object, name: str, hint: int, end_marker: str) -> tuple[int, str]:
    count = len(pages)  # type: ignore[arg-type]
    order = [hint] + [i for i in range(count) if i != hint]
    needle = f"{name} "
    for index in order:
        if not 0 <= index < count:
            continue
        flat = _norm(pages[index].extract_text() or "")  # type: ignore[index]
        start = flat.find(needle)
        while start >= 0:
            chunk = flat[start:]
            if " cantrip Casting Time:" in chunk[:80]:
                end = chunk.find(end_marker)
                if end > 0:
                    return index, chunk[:end].strip()
            start = flat.find(needle, start + len(needle))
    raise RuntimeError(f"SRD cantrip {name} was not found")


def main() -> None:
    artifact = build_artifact(PDF_PATH)
    OUT_PATH.write_text(json.dumps(artifact, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"wrote {OUT_PATH} ({len(artifact['cantrips'])} cantrips)")


if __name__ == "__main__":
    main()
