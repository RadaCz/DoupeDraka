"""Finish brittle Overview resume migration (handles CRLF)."""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(r"D:/DoupeDraka/frontend/e2e")


def ensure_imports(text: str, names: set[str]) -> str:
    m = re.search(
        r"import\s*\{([^}]+)\}\s*from\s*['\"]\./chapter-one-complete-ui-helpers\.ts['\"];",
        text,
    )
    if m:
        existing = {p.strip() for p in m.group(1).split(",") if p.strip()}
        merged = sorted(existing | names)
        return text[: m.start(1)] + "\n  " + ",\n  ".join(merged) + "\n" + text[m.end(1) :]
    insert = (
        "import {\n  "
        + ",\n  ".join(sorted(names))
        + ",\n} from './chapter-one-complete-ui-helpers.ts';\n"
    )
    pos = 0
    for m3 in re.finditer(r"^import .+?;\n", text, re.M):
        pos = m3.end()
    return text[:pos] + insert + text[pos:]


HARD = re.compile(
    r"[ \t]*const \w+ = page\.locator\(\s*['\"]\[data-action=[\"']continue-adventure[\"']\]['\"]\s*\);\r?\n"
    r"[ \t]*await expect\(\w+\)\.toBeVisible\(\{[^}]*\}\);\r?\n"
    r"[ \t]*await \w+\.click\(\);\r?\n"
)
HARD_NO_TIMEOUT = re.compile(
    r"[ \t]*const \w+ = page\.locator\(\s*['\"]\[data-action=[\"']continue-adventure[\"']\]['\"]\s*\);\r?\n"
    r"[ \t]*await expect\(\w+\)\.toBeVisible\(\);\r?\n"
    r"[ \t]*await \w+\.click\(\);\r?\n"
)
SOFT = re.compile(
    r"[ \t]*const \w+ = page\.locator\(\s*['\"]\[data-action=[\"']continue-adventure[\"']\]['\"]\s*\);\r?\n"
    r"[ \t]*if \(await \w+\.isVisible\(\{ timeout: 20_000 \}\)\.catch\(\(\) => false\)\) \{\r?\n"
    r"[ \t]*await \w+\.click\(\);\r?\n"
    r"[ \t]*\}\r?\n"
)
# leftover reuse of stale locator after soft replace
STALE_SOFT = re.compile(
    r"[ \t]*if \(await continueAfterFlame\.isVisible\(\{ timeout: 20_000 \}\)\.catch\(\(\) => false\)\) \{\r?\n"
    r"[ \t]*await continueAfterFlame\.click\(\);\r?\n"
    r"[ \t]*\}\r?\n"
)
TELEGRAM_OPEN = re.compile(
    r"[ \t]*const continueBtn = page\.locator\(\s*['\"]\[data-action=[\"']continue-adventure[\"']\]['\"]\s*\);\r?\n"
    r"[ \t]*if \(await continueBtn\.isVisible\(\{ timeout: 25_000 \}\)\.catch\(\(\) => false\)\) \{\r?\n"
    r"[ \t]*await continueBtn\.click\(\);\r?\n"
    r"[ \t]*return;\r?\n"
    r"[ \t]*\}\r?\n"
    r"[ \t]*const nav = page\.getByRole\('navigation', \{ name: MAIN_NAV \}\);\r?\n"
    r"[ \t]*await nav\.getByRole\('button', \{ name: /\^Adventure\$\|\^Hra\$/i \}\)\.click\(\);\r?\n"
)

MULTILINE_CONTINUE_ENTER = re.compile(
    r"[ \t]*const continueBtn = page\.getByRole\('button', \{\r?\n"
    r"[ \t]*name: /Continue adventure\|Pokračovat v dobrodružství(?:\|Pokračovat)?\|Enter the adventure\|Vstoupit/i,\r?\n"
    r"[ \t]*\}\);\r?\n"
    r"[ \t]*await expect\(continueBtn\.first\(\)\)\.toBeVisible\(\{ timeout: 25_000 \}\);\r?\n"
    r"[ \t]*await continueBtn\.first\(\)\.click\(\);\r?\n"
)
MULTILINE_CLICK_ONLY = re.compile(
    r"[ \t]*await page\.getByRole\('button', \{\r?\n"
    r"[ \t]*name: /Continue adventure\|Pokračovat v dobrodružství(?:\|Pokračovat)?\|Enter the adventure\|Vstoupit/i,\r?\n"
    r"[ \t]*\}\)\.first\(\)\.click\(\);\r?\n"
)
PLAY_LAYOUT = re.compile(
    r"[ \t]*const continueAdventure = page\.getByRole\('button', \{\r?\n"
    r"[ \t]*name: /Continue adventure\|Pokračovat v dobrodružství\|Pokračovat/i,\r?\n"
    r"[ \t]*\}\);\r?\n"
    r"[ \t]*if \(await continueAdventure\.isVisible\(\)\.catch\(\(\) => false\)\) \{\r?\n"
    r"[ \t]*await continueAdventure\.click\(\);\r?\n"
    r"[ \t]*\} else \{\r?\n"
    r"[ \t]*await page\.getByRole\('navigation', \{ name: MAIN_NAV \}\)"
    r"\.getByRole\('button', \{ name: /\^Hra\$\|\^Adventure\$/i \}\)\.click\(\);\r?\n"
    r"[ \t]*\}\r?\n"
)
OPEN_INTENT = re.compile(
    r"await page\.getByRole\('button', \{ name: /Continue adventure\|Pokračovat v dobrodružství\|Pokračovat/i \}\)\.click\(\);"
)
PLAYTEST4 = re.compile(
    r"await page\.getByRole\('button', \{ name: /Continue adventure\|Pokračovat v dobrodružství\|Pokračovat/i \}\)\.click\(\);"
)

changed = []
for path in sorted(ROOT.glob("*.spec.ts")):
    original = path.read_text(encoding="utf-8")
    text = original
    need: set[str] = set()

    if HARD.search(text):
        text = HARD.sub("  await clickOverviewResume(page);\n", text)
        need.add("clickOverviewResume")
    if HARD_NO_TIMEOUT.search(text):
        text = HARD_NO_TIMEOUT.sub("  await clickOverviewResume(page);\n", text)
        need.add("clickOverviewResume")
    if SOFT.search(text):
        text = SOFT.sub("  await tryClickOverviewResume(page);\n", text)
        need.add("tryClickOverviewResume")
    if STALE_SOFT.search(text):
        text = STALE_SOFT.sub("  await tryClickOverviewResume(page);\n", text)
        need.add("tryClickOverviewResume")
    if TELEGRAM_OPEN.search(text):
        text = TELEGRAM_OPEN.sub(
            "  if (await tryClickOverviewResume(page, 25_000)) return;\n"
            "  const nav = page.getByRole('navigation', { name: MAIN_NAV });\n"
            "  await nav.getByRole('button', { name: /^Adventure$|^Hra$/i }).click();\n",
            text,
        )
        need.add("tryClickOverviewResume")
    if MULTILINE_CONTINUE_ENTER.search(text):
        text = MULTILINE_CONTINUE_ENTER.sub("  await clickOverviewResumeOrEnter(page);\n", text)
        need.add("clickOverviewResumeOrEnter")
    if MULTILINE_CLICK_ONLY.search(text):
        text = MULTILINE_CLICK_ONLY.sub("  await clickOverviewResumeOrEnter(page);\n", text)
        need.add("clickOverviewResumeOrEnter")
    if PLAY_LAYOUT.search(text):
        text = PLAY_LAYOUT.sub(
            "    if (!(await tryClickOverviewResume(page, 5_000))) {\n"
            "      await page.getByRole('navigation', { name: MAIN_NAV })"
            ".getByRole('button', { name: /^Hra$|^Adventure$/i }).click();\n"
            "    }\n",
            text,
        )
        need.add("tryClickOverviewResume")
    if OPEN_INTENT.search(text):
        text = OPEN_INTENT.sub("await clickOverviewResume(page);", text)
        need.add("clickOverviewResume")

    if need and text != original:
        text = ensure_imports(text, need)
        path.write_text(text, encoding="utf-8", newline="\n")
        changed.append(path.name)
    elif text != original:
        path.write_text(text, encoding="utf-8", newline="\n")
        changed.append(path.name)

print("changed", len(changed))
for name in changed:
    print(name)
