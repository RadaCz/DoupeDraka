# Skill: Regression response

**Mandatory** when a change **increases red** (new CI failures, new failing phases, more jobs red than parent SHA).

## Triggers

- Pushed SHA fails jobs that passed on parent (or fails faster with new error class).
- Harness / typecheck newly red after a “fix” commit.
- Local full regression worse than before the slice (new `No tests found`, new phase fail).

## Steps (immediate — do not pile new work)

1. **Compare:** parent SHA vs tip — which jobs/phases/errors are **new** ([`auto-diagnose-on-red.md`](auto-diagnose-on-red.md)).
2. **Choose explicitly in chat:**
   - **Fix forward** — root cause is understood, the repair is bounded, and local proof checks the affected path.
   - **Revert** — the approach is wrong, scope has spread, or repair risk exceeds the value of keeping it; use a forward revert, never rewrite shared history.
3. **State reasoning** in one short paragraph (blast radius, risk of revert vs forward).
4. **Do not leave tip broken** while starting unrelated features, skills, or UI ([`stability-gate.md`](stability-gate.md)).
5. Continue repair or revert until the failure cause is resolved and verified. Commit count is not a safety criterion.
6. **Update STATE** classification (CI #, job, phase, error class) when the regression is on nightly tip.

## Session lesson (DEDICATED_SPECS)

Harness `0 errors` with regression `No tests found` was **worse** — fix forward required **dual-end validation** + `e2e-dedicated`, not another unrelated commit on top.
