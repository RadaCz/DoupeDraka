"""Extract the SRD 5.1 shadow Strength Drain action.

The PDF is gitignored (``SRD_CC_v5.1.pdf``). Regeneration:

    python scripts/extract_srd51_shadow_strength_drain.py

The action is on the shadow stat block (page index 344 is tried first).
pypdf splits ``corpse`` and the hyphen in ``non-evil``. Those two splits are
repaired. The new-shadow sentence is recorded and not implemented.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
PDF_PATH = REPO / "SRD_CC_v5.1.pdf"
OUT_PATH = REPO / "data" / "srd" / "srd51_shadow_strength_drain.json"
PAGE_HINT = 344

_DRAIN = re.compile(
    r"Strength Drain\. Melee Weapon Attack: \+(?P<attack>\d+) to hit, reach (?P<reach>\d+) ft\., "
    r"one creature\. Hit: (?P<average>\d+) \(2d(?P<sides>\d+) \+ (?P<bonus>\d+)\) necrotic damage, "
    r"and the target's Strength score is reduced by 1d(?P<drain>\d+)\. "
    r"The target dies if this reduces its Strength to 0\. "
    r"Otherwise, the reduction lasts until the target finishes a short or long rest\. "
    r"If a non-evil humanoid dies from this attack, a new shadow rises from the corpse "
    r"1d(?P<spawn_die>\d+) hours later\."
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
        .replace("corp se", "corpse")
    )
    text = re.sub(r"non-\W*evil", "non-evil", text)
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
        match = _DRAIN.search(flat)
        if not match:
            continue
        drain_sides = int(match.group("drain"))
        return {
            "source_pdf": "SRD_CC_v5.1.pdf",
            "source_note": (
                "Creative Commons SRD 5.1 at the repo root. Gitignored "
                "(.gitignore: SRD_CC_v5.1.pdf); CI checks the JSON, not the PDF."
            ),
            "extractor": "scripts/extract_srd51_shadow_strength_drain.py",
            "pdf_page_index": index,
            "quote": match.group(0),
            "attack_bonus": int(match.group("attack")),
            "reach_ft": int(match.group("reach")),
            "damage_dice": f"2d{int(match.group('sides'))}",
            "damage_bonus": int(match.group("bonus")),
            "damage_type": "necrotic",
            "average_damage": int(match.group("average")),
            "strength_dice": f"1d{drain_sides}",
            "dies_at_strength": 0,
            "ends_on": ["short rest", "long rest"],
            "spawn_on_death": {
                "implemented": False,
                "note": (
                    f"A new shadow rises from a non-evil humanoid corpse "
                    f"1d{int(match.group('spawn_die'))} hours later. This game does not spawn it."
                ),
            },
        }
    raise RuntimeError("SRD shadow Strength Drain was not found")


def main() -> None:
    artifact = build_artifact(PDF_PATH)
    OUT_PATH.write_text(json.dumps(artifact, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"wrote {OUT_PATH}")


if __name__ == "__main__":
    main()
