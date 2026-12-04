# Repository tools

Maintained **offline developer utilities** for this repo. They are not imported by the
application at runtime.

| Script | Purpose |
|--------|---------|
| `audit_cs_suspects.py` | Audit Czech UI strings for missing diacritics / suspect ASCII |
| `polish_cs_i18n.py` | Batch polish helpers for `frontend/src/i18n.tsx` (manual review) |
| `progression_scenarios.py` | Simulate XP / level progression scenarios against engine rules |
| `simulate_story_main_path.py` | Walk chapter-one main quest path via engine (smoke / balance) |

The encounter **balance calculator** used in production lives in `app/engine/tools.py`
and is covered by application tests.

## Archive

`archive/brain_step1.py` and `archive/step1_patch.py` are **historical one-off** helpers
from an earlier repository step. Do not run them against the current tree.

## Removed staging patch scripts

One-off `stage_*.py` index/staging scripts were removed from the repo (2026-12 hygiene).
They were never referenced by CI or the app; use normal git workflow instead.

## Local-only files

Paths matching `tools/_*` are ignored by git (scratch helpers on your machine).
Do not commit them.