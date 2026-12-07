"""Extract the SRD 5.1 bandit scimitar and light crossbow lines.

The PDF is gitignored (``SRD_CC_v5.1.pdf`` at the repo root). Regeneration:

    python scripts/extract_srd51_bandit_attacks.py

Heuristics:

- The bandit stat block is the page that contains ``Challenge 1/8 (25 XP)``
  and ``Bandits rove``. Page index 396 is tried first.
- pypdf splits ``Attack`` into ``Att ack`` on that page. That one split is
  repaired. The assassin's poisoned crossbow (``+6``, ``80/320``) does not match.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
PDF_PATH = REPO / "SRD_CC_v5.1.pdf"
OUT_PATH = REPO / "data" / "srd" / "srd51_bandit_attacks.json"

PAGE_HINT = 396

_BLOCK = re.compile(
    r"Scimitar\. Melee Weapon Attack: \+(?P<scim_atk>\d+) to hit, reach (?P<reach>\d+) ft\., "
    r"one target\. Hit: (?P<scim_avg>\d+) \(1d(?P<scim_sides>\d+) \+ (?P<scim_bonus>\d+)\) "
    r"slashing damage\. "
    r"Light Crossbow\. Ranged Weapon Attack: \+(?P<x_atk>\d+) to hit, "
    r"range (?P<near>\d+) ft\./(?P<far>\d+) ft\., one target\. "
    r"Hit: (?P<x_avg>\d+) \(1d(?P<x_sides>\d+) \+ (?P<x_bonus>\d+)\) piercing damage\."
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
        .replace("Att ack", "Attack")
    )
    return re.sub(r"\s+", " ", text).strip()


def _open_reader(pdf_path: Path):
    from pypdf import PdfReader

    if not pdf_path.is_file():
        raise FileNotFoundError(pdf_path)
    return PdfReader(str(pdf_path))


def build_artifact(pdf_path: Path) -> dict:
    reader = _open_reader(pdf_path)
    pages = reader.pages
    count = len(pages)
    order = [PAGE_HINT] + [i for i in range(count) if i != PAGE_HINT]
    for index in order:
        if not 0 <= index < count:
            continue
        flat = _norm(pages[index].extract_text() or "")
        if "Challenge 1/8 (25 XP)" not in flat or "Bandits rove" not in flat:
            continue
        match = _BLOCK.search(flat)
        if not match:
            continue
        return _artifact(index, match)
    raise RuntimeError("SRD bandit scimitar and light crossbow were not found")


def _artifact(index: int, match: re.Match[str]) -> dict:
    scim_sides = int(match.group("scim_sides"))
    x_sides = int(match.group("x_sides"))
    scimitar = match.group(0).split(" Light Crossbow. ")[0]
    crossbow = "Light Crossbow. " + match.group(0).split(" Light Crossbow. ", 1)[1]
    return {
        "source_pdf": "SRD_CC_v5.1.pdf",
        "source_note": (
            "Creative Commons SRD 5.1 at the repo root. Gitignored "
            "(.gitignore: SRD_CC_v5.1.pdf); CI checks the JSON, not the PDF."
        ),
        "extractor": "scripts/extract_srd51_bandit_attacks.py",
        "pdf_page_index": index,
        "scimitar": {
            "attack_bonus": int(match.group("scim_atk")),
            "reach_ft": int(match.group("reach")),
            "damage_dice": f"1d{scim_sides}",
            "damage_bonus": int(match.group("scim_bonus")),
            "average_damage": int(match.group("scim_avg")),
            "damage_type": "slashing",
            "quote": scimitar,
        },
        "light_crossbow": {
            "attack_bonus": int(match.group("x_atk")),
            "normal_range_ft": int(match.group("near")),
            "long_range_ft": int(match.group("far")),
            "damage_dice": f"1d{x_sides}",
            "damage_bonus": int(match.group("x_bonus")),
            "average_damage": int(match.group("x_avg")),
            "damage_type": "piercing",
            "quote": crossbow,
        },
    }


def main() -> None:
    artifact = build_artifact(PDF_PATH)
    OUT_PATH.write_text(json.dumps(artifact, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"wrote {OUT_PATH}")


if __name__ == "__main__":
    main()
