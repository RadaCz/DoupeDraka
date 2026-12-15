# Skill: Cost awareness

**Mandatory.** Minimize redundant GitHub Actions minutes while keeping **CI as truth** for verification.

## Principles

1. **Investigate locally first** — smallest repro:
   - Harness: `node e2e/validate-e2e-harness.mjs`, `pytest tests/test_e2e_harness_validation.py`
   - Frontend: `npm run typecheck:e2e`, vitest for touched UI
   - One failing Playwright phase: `run-tests.mjs` / CLI with `--project=…` + spec path
2. **Push = integrated verification** — each code push runs the full workflow matrix (~14 e2e shards + backend jobs). Keep commits atomic by class, locally verify the complete related stage, then push its commits together. There is no commit-count or commit-order limit. Docs-only pushes still run contracts and skip the heavy matrix when a full-matrix ancestor exists.
3. **Do not** push “try 1”, “try 2” without new evidence; use local gates from [`post-action-verification.md`](post-action-verification.md).
4. **Track session burn** (report in chat when material):
   - Count **workflow runs triggered** this session (run #s)
   - Rough minutes: sum job durations from API or note “full matrix × N pushes”
   - Example: “Session CI: pushes triggered #721–#724; ~4 full matrices; regression job ~1–25 min each.”
5. **Prefer** extending harness validation over another full regression push when the failure mode is “config said OK, runner said no” (see DEDICATED_SPECS / smoke-ignore class).

## When CI is still required

- After harness / `ci.yml` / cross-job changes
- Declaring tip **green** for STATE unlock
- Owner explicitly requests full matrix
