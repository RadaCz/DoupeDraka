# Repository tools

Maintained **offline developer utilities** for this repo. They are not imported by the
application at runtime.

## GitHub CLI (`gh`) and `GH_TOKEN`

Agents and local shells **do not** auto-load repo-root `.env`. Put `GH_TOKEN=…` there
(never commit it). Use one of:

| Entry | Example |
|-------|---------|
| Python wrapper (canonical) | `python tools/gh_with_env.py run list --branch agent/nightly-development -L 3` |
| Windows `tools/gh.cmd` | `tools\gh.cmd run view <run-id> --json jobs` |
| PowerShell `tools/gh.ps1` | `.\tools\gh.ps1 auth status` |
| Optional profile alias | `function gh { python /path/to/repo/tools/gh_with_env.py @args }` |

`tools/agent_gates.py` (`stability-gate` CI tip check) imports `gh_with_env.run_gh`.

**CI:** `.github/workflows/ci.yml` uses the default `GITHUB_TOKEN` from GitHub Actions
for checkout and in-workflow API access — no repo `.env` on runners.

| Script | Purpose |
|--------|---------|
| `audit_cs_suspects.py` | Audit Czech UI strings for missing diacritics / suspect ASCII |
| `polish_cs_i18n.py` | Batch polish helpers for `frontend/src/i18n.tsx` (manual review) |
| `progression_scenarios.py` | Simulate XP / level progression scenarios against engine rules |
| `simulate_story_main_path.py` | Walk chapter-one main quest path via engine (smoke / balance) |
| `gh_with_env.py` | Load `GH_TOKEN` from `.env`, run `gh` (used by `agent_gates` stability-gate) |
| `gh.cmd` / `gh.ps1` | Thin Windows launchers for `gh_with_env.py` |
| `play-chapter-one-local.mjs` / `.bat` / `.ps1` | One-shot local Mini App play (API + Vite + browser); see README § Chapter One v prohlížeči |
| `verify_railway_invite_sha.py` | Owner gate **#29**: compare `GET /health` `git_sha` to green `main` tip (no fake SHA) |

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