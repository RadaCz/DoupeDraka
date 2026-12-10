# Skill: Post-action verification

**Mandatory** after implementing a slice, **before push** (and after push, continue with CI-as-truth).

## Pre-push checklist (run, do not skip)

1. **Clean tree for this slice** — `git status`; only intended paths modified; correct **commit class** ([`clean-commits.md`](clean-commits.md)).
2. **Path-specific gates** from [`blast-radius-map.md`](blast-radius-map.md):
   - `frontend/e2e/**` → `validate-e2e-harness.mjs` + `pytest tests/test_e2e_harness_validation.py`
   - `playwright.config.ts` / `.mjs` harness → `npm run typecheck:e2e`
   - `app/api.py` routes → rate-limit tests if routes changed
3. **Post-action reflection block** (chat): what you ran, exit codes, predicted CI jobs still at risk.
4. **Pre-action reflection** already posted for this commit ([`pre-action-reflection.md`](pre-action-reflection.md)).

## Post-push

1. Note new **CI run #** immediately.
2. Apply [`auto-diagnose-on-red.md`](auto-diagnose-on-red.md) if red; do not start unrelated queue work until slice is repaired or two fix attempts exhausted.
3. Update STATE snapshot (tip SHA, run #, classification) when the slice changes nightly truth.

## Anti-pattern from incidents

Fixing typecheck while regression still schedules ignored specs → always run **harness validation** after **any** change to `SUITE_PHASES`, `DEDICATED_SPECS`, or Playwright projects in the same session.