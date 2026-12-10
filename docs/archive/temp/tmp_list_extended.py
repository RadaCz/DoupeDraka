import re
from pathlib import Path

text = Path(r"D:/DoupeDraka/frontend/e2e/run-tests.mjs").read_text(encoding="utf-8")
ded_block = text.split("const DEDICATED_SPECS")[1].split("};")[0]
ded = re.findall(r"['\"](e2e/[^'\"]+\.spec\.ts)['\"]", ded_block)
archive = re.findall(
    r"['\"]([^'\"]+\.spec\.ts)['\"]",
    text.split("SCREENSHOT_ARCHIVE_SPECS")[1].split("];")[0],
)
owned = re.findall(
    r"['\"]([^'\"]+\.spec\.ts)['\"]",
    text.split("SMOKE_OWNED_ELSEWHERE")[1].split("]);")[0],
)
specs = sorted(p.name for p in Path(r"D:/DoupeDraka/frontend/e2e").glob("*.spec.ts"))
dedicated = set(Path(d).name for d in ded) | {"visual-baseline.spec.ts"} | set(owned) | set(archive)
leftovers = [s for s in specs if s not in dedicated]
print("dedicated", len(dedicated))
print("leftovers", len(leftovers))
for s in leftovers:
    print(s)
