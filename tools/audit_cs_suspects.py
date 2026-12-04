"""One-off audit helper for V3.1 pre-commit — prints classified soft suspects."""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
I18N = ROOT / "frontend" / "src" / "i18n.tsx"

ALLOW_ASCII = {
    "SRD", "XP", "HP", "API", "MENU", "JSON", "Telegram", "Fighter", "Wizard", "Rogue",
    "Paladin", "Ranger", "Champion", "Lite", "Normal", "Doupě", "Draka", "Caldus", "Nib",
    "Goblin", "DEX", "AC", "DC", "d20", "k20", "OZ", "ST",
}
SRD_PATTERN = re.compile(
    r"\b(Fire Bolt|Cure Wounds|Magic Missile|Mage Hand|Eldritch Blast|OpenRouter|Creative Commons|Mini App)\b",
    re.I,
)

def extract_cs_entries(text: str) -> list[tuple[str, str]]:
    start = text.index("const cs: Record<string, string> = {")
    end = text.index("\n};", start)
    out: list[tuple[str, str]] = []
    key_re = re.compile(r"^\s*'((?:[^'\\]|\\.)*)':\s*'((?:[^'\\]|\\.)*)',?\s*$")
    for line in text[start:end].split("\n"):
        m = key_re.match(line)
        if m:
            out.append((m.group(1), m.group(2)))
    return out


def classify(value: str) -> str:
    if SRD_PATTERN.search(value):
        return "C"
    if re.search(r"\{[^}]+\}", value):
        return "B"
    words = re.findall(r"[A-Za-zÁ-ž]+", value)
    missing = [
        w for w in words
        if len(w) >= 5
        and w not in ALLOW_ASCII
        and not re.match(r"^[A-Z]{2,}$", w)
        and not re.match(r"^[A-Z][a-z]+$", w)
        and not re.search(r"[áčďéěíňóřšťúůýž]", w)
        and re.search(r"(eni|osti|ovat|itel|nych|sky|ska|uje|aj|em)$", w, re.I)
    ]
    if missing:
        return "A"
    if all(re.match(r"^[A-Z0-9 .–—-]+$", value) or not words for _ in [0]):
        pass
    if not words:
        return "D"
    ascii_only = [w for w in words if w.isascii() and len(w) >= 4 and not re.search(r"[áčďéěíňóřšťúůýž]", w)]
    if not ascii_only:
        return "D"
    if all(w in ALLOW_ASCII or re.match(r"^[A-Z][a-z]+$", w) for w in ascii_only):
        return "C"
    return "A"


def main() -> None:
    text = I18N.read_text(encoding="utf-8")
    entries = extract_cs_entries(text)
    buckets: dict[str, list[str]] = {"A": [], "B": [], "C": [], "D": []}
    for key, val in entries:
        cat = classify(val)
        if cat == "A" and len(buckets["A"]) < 200:
            buckets["A"].append(f"{key[:40]}… → {val[:80]}…" if len(val) > 80 else f"{key} → {val}")
    for cat in buckets:
        print(f"{cat}: {len([e for e in entries if classify(e[1]) == cat])}")
    print("--- A samples (first 25) ---")
    for line in buckets["A"][:25]:
        print(line)


if __name__ == "__main__":
    main()
