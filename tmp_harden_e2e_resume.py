"""One-shot: route brittle Overview resume clicks through shared helpers."""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(r"D:/DoupeDraka/frontend/e2e")

HARD = re.compile(
    r"""[ \t]*const continueBtn = page\.locator\(\s*['\"]\[data-action=["']continue-adventure["']\]['\"]\s*\);\n"""
    r"""[ \t]*await expect\(continueBtn\)\.toBeVisible\(\{ timeout: 20_000 \}\);\n"""
    r"""[ \t]*await continueBtn\.click\(\);\n""",
)
SOFT = re.compile(
    r"""[ \t]*const continueBtn = page\.locator\(\s*['\"]\[data-action=["']continue-adventure["']\]['\"]\s*\);\n"""
    r"""[ \t]*if \(await continueBtn\.isVisible\(\{ timeout: 20_000 \}\)\.catch\(\(\) => false\)\) \{\n"""
    r"""[ \t]*await continueBtn\.click\(\);\n"""
    r"""[ \t]*\}\n""",
)
# cleric-channel uses continueAfterFlame variable too
SOFT_NAMED = re.compile(
    r"""[ \t]*const (?P<var>\w+) = page\.locator\(\s*['\"]\[data-action=["']continue-adventure["']\]['\"]\s*\);\n"""
    r"""[ \t]*if \(await (?P=var)\.isVisible\(\{ timeout: 20_000 \}\)\.catch\(\(\) => false\)\) \{\n"""
    r"""[ \t]*await (?P=var)\.click\(\);\n"""
    r"""[ \t]*\}\n""",
)
INCOMPLETE_CLICK = re.compile(
    r"""await page\.getByRole\(\s*['\"]button['\"]\s*,\s*\{\s*name:\s*/continue adventure\|pokra[cč]ovat/i\s*\}\s*\)\.click\(\);""",
    re.IGNORECASE,
)
INCOMPLETE_CLICK2 = re.compile(
    r"""await page\.getByRole\(\s*['\"]button['\"]\s*,\s*\{\s*name:\s*/Continue adventure\|Pokračovat v dobrodružství/i\s*\}\s*\)\.click\(\);""",
)
DUAL_ACTION = re.compile(
    r"""await page\.locator\(\s*['\"]\[data-action=["']continue-adventure["']\],\s*\[data-action=["']return-to-fight["']\]['\"]\s*\)\.first\(\)\.click\(\);"""
)

HELPER_IMPORT_CLICK = "clickOverviewResume"
HELPER_IMPORT_TRY = "tryClickOverviewResume"
HELPER_MOD = "./chapter-one-complete-ui-helpers.ts"


def ensure_imports(text: str, names: set[str]) -> str:
    if not names:
        return text
    # Already imported from helpers?
    m = re.search(
        r"import\s*\{([^}]+)\}\s*from\s*['\"]\./chapter-one-complete-ui-helpers\.ts['\"];",
        text,
    )
    if m:
        existing = {p.strip() for p in m.group(1).split(",") if p.strip()}
        merged = sorted(existing | names)
        return text[: m.start(1)] + "\n  " + ",\n  ".join(merged) + "\n" + text[m.end(1) :]
    # Insert after first import block line
    insert = "import {\n  " + ",\n  ".join(sorted(names)) + f",\n}} from '{HELPER_MOD}';\n"
    # Prefer after playwright import
    m2 = re.search(r"^import .+$", text, re.M)
    if not m2:
        return insert + text
    # after last consecutive import
    pos = 0
    for m3 in re.finditer(r"^import .+?;\n", text, re.M):
        pos = m3.end()
    return text[:pos] + insert + text[pos:]


changed = []
for path in sorted(ROOT.glob("*.spec.ts")):
    original = path.read_text(encoding="utf-8")
    text = original
    need: set[str] = set()

    if HARD.search(text):
        text = HARD.sub("  await clickOverviewResume(page);\n", text)
        need.add(HELPER_IMPORT_CLICK)
    if SOFT_NAMED.search(text):
        text = SOFT_NAMED.sub("  await tryClickOverviewResume(page);\n", text)
        need.add(HELPER_IMPORT_TRY)
    if SOFT.search(text):
        text = SOFT.sub("  await tryClickOverviewResume(page);\n", text)
        need.add(HELPER_IMPORT_TRY)
    if INCOMPLETE_CLICK.search(text):
        text = INCOMPLETE_CLICK.sub("await clickOverviewResume(page);", text)
        need.add(HELPER_IMPORT_CLICK)
    if INCOMPLETE_CLICK2.search(text):
        text = INCOMPLETE_CLICK2.sub("await clickOverviewResume(page);", text)
        need.add(HELPER_IMPORT_CLICK)
    if DUAL_ACTION.search(text):
        text = DUAL_ACTION.sub("await clickOverviewResume(page);", text)
        need.add(HELPER_IMPORT_CLICK)

    # first-session hard sole without expect timeout 20k variant
    text2 = re.sub(
        r"""[ \t]*const continueBtn = page\.locator\(\s*['\"]\[data-action=["']continue-adventure["']\]['\"]\s*\);\n"""
        r"""[ \t]*await expect\(continueBtn\)\.toBeVisible\(\);\n"""
        r"""[ \t]*await continueBtn\.click\(\);\n""",
        "  await clickOverviewResume(page);\n",
        text,
    )
    if text2 != text:
        text = text2
        need.add(HELPER_IMPORT_CLICK)

    # telegram-webview may differ
    text3 = re.sub(
        r"""[ \t]*const continueBtn = page\.locator\(\s*['\"]\[data-action=["']continue-adventure["']\]['\"]\s*\);\n"""
        r"""[ \t]*await expect\(continueBtn\)\.toBeVisible\(\{ timeout: [^}]+\}\);\n"""
        r"""[ \t]*await continueBtn\.click\(\);\n""",
        "  await clickOverviewResume(page);\n",
        text,
    )
    if text3 != text:
        text = text3
        need.add(HELPER_IMPORT_CLICK)

    if need and text != original:
        text = ensure_imports(text, need)
        path.write_text(text, encoding="utf-8")
        changed.append(path.name)

print("changed", len(changed))
for name in changed:
    print(name)
