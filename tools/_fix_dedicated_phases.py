import re
from pathlib import Path

path = Path(__file__).resolve().parents[1] / "frontend/e2e/e2e-harness-config.mjs"
text = path.read_text(encoding="utf-8")
text = text.replace("['--project=e2e-smoke', DEDICATED_SPECS.", "dedicatedSpecPhase(DEDICATED_SPECS.")
text = re.sub(
    r"dedicatedSpecPhase\((DEDICATED_SPECS\.\w+(?:, '--retries=0')?)\],",
    r"dedicatedSpecPhase(\1),",
    text,
)
for spec in ("adventure-chronicle-screenshots", "fantasy-combat-character-visual-slice"):
    old = f"['--project=e2e-smoke', 'e2e/{spec}.spec.ts']"
    new = f"dedicatedSpecPhase('e2e/{spec}.spec.ts')"
    text = text.replace(old, new)
path.write_text(text, encoding="utf-8")